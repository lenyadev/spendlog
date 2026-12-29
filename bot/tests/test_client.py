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
