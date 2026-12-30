import json
from datetime import UTC, datetime
from decimal import Decimal

import httpx
import pytest

from bot.api.client import (
    ChatNotLinkedError,
    InvalidLinkCodeError,
    NothingToUndoError,
    SpendlogClient,
)


def _make_client(handler) -> SpendlogClient:
    client = SpendlogClient(base_url="http://backend:8000", bot_secret="secret-123")
    client._client = httpx.AsyncClient(
        base_url="http://backend:8000",
        headers={"X-Bot-Secret": "secret-123"},
        transport=httpx.MockTransport(handler),
    )
    return client


async def test_link_chat_sends_secret_and_payload():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["secret"] = request.headers.get("X-Bot-Secret")
        captured["path"] = request.url.path
        captured["body"] = json.loads(request.content)
        return httpx.Response(204)

    client = _make_client(handler)
    await client.link_chat(code="ABC123", chat_id=100500, username="leo")
    await client.close()

    assert captured == {
        "secret": "secret-123",
        "path": "/telegram/bot/link",
        "body": {"code": "ABC123", "chat_id": 100500, "username": "leo"},
    }


async def test_link_chat_invalid_code_raises():
    client = _make_client(lambda _: httpx.Response(400))
    with pytest.raises(InvalidLinkCodeError):
        await client.link_chat(code="BAD", chat_id=100500, username=None)
    await client.close()


async def test_unlinked_chat_raises_403():
    client = _make_client(lambda _: httpx.Response(403))
    with pytest.raises(ChatNotLinkedError):
        await client.get_categories(chat_id=999)
    await client.close()


async def test_undo_nothing_raises_404():
    client = _make_client(lambda _: httpx.Response(404))
    with pytest.raises(NothingToUndoError):
        await client.undo_last_transaction(chat_id=100500)
    await client.close()


async def test_create_transaction_payload_and_response():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            201,
            json={"id": 42, "amount": "250.00", "comment": "Кофе"},
        )

    client = _make_client(handler)
    dt = datetime(2026, 12, 29, 12, 0, tzinfo=UTC)
    tx = await client.create_transaction(
        chat_id=100500,
        idempotency_key="tg:100500:7",
        category_id=3,
        amount=Decimal("250.00"),
        date=dt,
        comment="Кофе",
    )
    await client.close()

    assert tx["id"] == 42
    assert captured["body"] == {
        "chat_id": 100500,
        "idempotency_key": "tg:100500:7",
        "category_id": 3,
        "amount": "250.00",
        "date": dt.isoformat(),
        "comment": "Кофе",
        "type": "expense",
        "tags": [],
    }


async def test_weekly_summaries_and_ack():
    def handler(request: httpx.Request) -> httpx.Response:
        if (
            request.method == "GET"
            and request.url.path == "/telegram/bot/summaries/pending"
        ):
            assert request.url.params["week_key"] == "2026-W53"
            return httpx.Response(
                200,
                json=[
                    {"chat_id": 100500, "total_spent": "500.00", "top_categories": []}
                ],
            )
        if (
            request.method == "POST"
            and request.url.path == "/telegram/bot/summaries/ack"
        ):
            assert json.loads(request.content) == {
                "chat_id": 100500,
                "week_key": "2026-W53",
            }
            return httpx.Response(204)
        return httpx.Response(500)

    client = _make_client(handler)
    pending = await client.get_pending_summaries("2026-W53")
    assert len(pending) == 1
    assert pending[0]["chat_id"] == 100500

    await client.ack_summary(chat_id=100500, week_key="2026-W53")
    await client.close()


async def test_create_income_with_tags():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = json.loads(request.content)
        return httpx.Response(201, json={"id": 43, "amount": "50000.00"})

    client = _make_client(handler)
    dt = datetime(2026, 12, 29, 12, 0, tzinfo=UTC)
    await client.create_transaction(
        chat_id=100500,
        idempotency_key="tg:100500:8",
        category_id=5,
        amount=Decimal("50000.00"),
        date=dt,
        comment="Зарплата",
        tx_type="income",
        tags=["работа"],
    )
    await client.close()

    assert captured["body"]["type"] == "income"
    assert captured["body"]["tags"] == ["работа"]


async def test_get_categories_report():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/telegram/bot/reports/categories"
        assert request.url.params["chat_id"] == "100500"
        assert request.url.params["date_from"] == "2026-12-01"
        assert request.url.params["date_to"] == "2026-12-30"
        assert request.url.params["type"] == "expense"
        return httpx.Response(
            200,
            json={
                "total": "1500.00",
                "items": [
                    {"category_id": 1, "category_name": "Еда", "total": "1500.00"}
                ],
            },
        )

    client = _make_client(handler)
    report = await client.get_categories_report(
        chat_id=100500, date_from="2026-12-01", date_to="2026-12-30"
    )
    await client.close()

    assert report["total"] == "1500.00"
    assert len(report["items"]) == 1


async def test_get_budgets_overview():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/telegram/bot/budgets"
        assert request.url.params["chat_id"] == "100500"
        assert request.url.params["month"] == "2026-12"
        return httpx.Response(
            200,
            json={
                "month": "2026-12",
                "overall": None,
                "categories": [],
                "flexible": [],
            },
        )

    client = _make_client(handler)
    overview = await client.get_budgets_overview(chat_id=100500, month="2026-12")
    await client.close()

    assert overview["month"] == "2026-12"


async def test_get_goals_and_add_contribution():
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path == "/telegram/bot/goals":
            assert request.url.params["chat_id"] == "100500"
            return httpx.Response(
                200,
                json=[{"id": 7, "name": "Отпуск", "target_amount": "100000.00"}],
            )
        if (
            request.method == "POST"
            and request.url.path == "/telegram/bot/goals/7/contributions"
        ):
            captured["body"] = json.loads(request.content)
            return httpx.Response(201, json={"id": 11, "amount": "5000.00"})
        return httpx.Response(500)

    client = _make_client(handler)
    goals = await client.get_goals(chat_id=100500)
    assert len(goals) == 1
    assert goals[0]["id"] == 7

    dt = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)
    contrib = await client.add_goal_contribution(
        chat_id=100500,
        goal_id=7,
        amount=Decimal("5000.00"),
        date=dt,
        comment="С зарплаты",
    )
    await client.close()

    assert contrib["id"] == 11
    assert captured["body"] == {
        "chat_id": 100500,
        "amount": "5000.00",
        "date": dt.isoformat(),
        "comment": "С зарплаты",
    }


async def test_suggest_category():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/telegram/bot/categories/suggest"
        assert request.url.params["chat_id"] == "100500"
        assert request.url.params["comment"] == "Яндекс Такси"
        return httpx.Response(200, json={"category_id": 4})

    client = _make_client(handler)
    cat_id = await client.suggest_category(chat_id=100500, comment="Яндекс Такси")
    await client.close()

    assert cat_id == {"category_id": 4}


async def test_get_templates_and_digest():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/telegram/bot/templates":
            assert request.url.params["chat_id"] == "100500"
            return httpx.Response(
                200,
                json=[{"id": 1, "name": "Утренний кофе", "amount": "250.00"}],
            )
        if request.url.path == "/telegram/bot/digest":
            assert request.url.params["chat_id"] == "100500"
            return httpx.Response(
                200,
                json={
                    "daily_budget": "1500",
                    "remaining_days": 10,
                    "overall_remaining": "15000.00",
                    "allocation": {"groups": []},
                    "insights": [],
                },
            )
        return httpx.Response(500)

    client = _make_client(handler)
    templates = await client.get_templates(chat_id=100500)
    assert len(templates) == 1
    assert templates[0]["name"] == "Утренний кофе"

    digest = await client.get_digest(chat_id=100500)
    assert digest["daily_budget"] == "1500"
    await client.close()
