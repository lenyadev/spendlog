from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from httpx import AsyncClient

from spendlog.core.settings import get_settings


@pytest.fixture
def bot_headers() -> dict[str, str]:
    return {"X-Bot-Secret": get_settings().bot_api_secret}


async def _register_and_login(client: AsyncClient, email: str) -> dict[str, str]:
    reg = await client.post(
        "/auth/register",
        json={"email": email, "password": "StrongPassword123!"},
    )
    if reg.status_code in (200, 201):
        data = reg.json()
        if "access_token" in data:
            return {"Authorization": f"Bearer {data['access_token']}"}
        if "access_token" in reg.cookies:
            return {"Authorization": f"Bearer {reg.cookies['access_token']}"}

    login = await client.post(
        "/auth/login",
        json={"email": email, "password": "StrongPassword123!"},
    )
    login_data = login.json()
    token = login_data.get("access_token") or login.cookies.get("access_token", "")
    return {"Authorization": f"Bearer {token}"}


async def test_bot_endpoints_require_valid_secret(client: AsyncClient):
    res_no_header = await client.get("/telegram/bot/categories", params={"chat_id": 1})
    assert res_no_header.status_code in (401, 422)

    res_wrong = await client.get(
        "/telegram/bot/categories",
        params={"chat_id": 1},
        headers={"X-Bot-Secret": "wrong-secret"},
    )
    assert res_wrong.status_code == 401


async def test_unlinked_chat_returns_403(
    client: AsyncClient, bot_headers: dict[str, str]
):
    res = await client.get(
        "/telegram/bot/categories",
        params={"chat_id": 999999},
        headers=bot_headers,
    )
    assert res.status_code == 403


async def test_full_telegram_flow(
    client: AsyncClient,
    auth_headers: dict[str, str],
    bot_headers: dict[str, str],
    create_category,
):
    category = await create_category(auth_headers, name="Еда")

    status_res = await client.get("/telegram/status", headers=auth_headers)
    assert status_res.status_code == 200
    assert status_res.json() == {"linked": False, "username": None}

    code_res = await client.post("/telegram/link-code", headers=auth_headers)
    assert code_res.status_code == 201
    code = code_res.json()["code"]

    link_res = await client.post(
        "/telegram/bot/link",
        json={"code": code, "chat_id": 555777, "username": "test_bot_user"},
        headers=bot_headers,
    )
    assert link_res.status_code == 204

    status_after = await client.get("/telegram/status", headers=auth_headers)
    assert status_after.json() == {"linked": True, "username": "test_bot_user"}

    cats_res = await client.get(
        "/telegram/bot/categories",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert cats_res.status_code == 200
    assert any(c["id"] == category["id"] for c in cats_res.json())

    tx_payload = {
        "chat_id": 555777,
        "idempotency_key": "tg:555777:101",
        "category_id": category["id"],
        "amount": "250.00",
        "date": "2026-12-29T12:00:00+00:00",
        "comment": "Кофе 250",
        "type": "expense",
    }
    tx1 = await client.post(
        "/telegram/bot/transactions", json=tx_payload, headers=bot_headers
    )
    tx2 = await client.post(
        "/telegram/bot/transactions", json=tx_payload, headers=bot_headers
    )
    assert tx1.status_code == 201
    assert tx2.status_code == 201
    assert tx1.json()["id"] == tx2.json()["id"]

    suggest_res = await client.get(
        "/telegram/bot/categories/suggest",
        params={"chat_id": 555777, "comment": "кофе 250"},
        headers=bot_headers,
    )
    assert suggest_res.status_code == 200
    assert suggest_res.json() == {
        "category_id": category["id"],
        "source": "history",
        "confidence": None,
    }

    report_res = await client.get(
        "/telegram/bot/reports/categories",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert report_res.status_code == 200
    assert report_res.json()["total"] == "250.00"

    budget_res = await client.get(
        "/telegram/bot/budgets",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert budget_res.status_code == 200
    assert "overall" in budget_res.json()

    tpl_res = await client.get(
        "/telegram/bot/templates",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert tpl_res.status_code == 200
    assert isinstance(tpl_res.json(), list)

    goals_res = await client.get(
        "/telegram/bot/goals",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert goals_res.status_code == 200
    assert isinstance(goals_res.json(), list)

    digest_res = await client.get(
        "/telegram/bot/digest",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert digest_res.status_code == 200
    assert "allocation" in digest_res.json()
    assert "insights" in digest_res.json()

    undo_res = await client.delete(
        "/telegram/bot/transactions/last",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert undo_res.status_code == 200
    assert undo_res.json()["id"] == tx1.json()["id"]

    unlink_res = await client.delete("/telegram/link", headers=auth_headers)
    assert unlink_res.status_code == 204


async def test_create_transaction_future_date_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_category,
):
    category = await create_category(auth_headers, name="Кафе")
    future_iso = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    res = await client.post(
        "/transactions",
        headers=auth_headers,
        json={
            "type": "expense",
            "amount": "250.00",
            "date": future_iso,
            "category_id": category["id"],
            "comment": "Будущий кофе",
        },
    )
    assert res.status_code == 422


async def test_bot_update_amount_and_foreign_isolation(
    client: AsyncClient,
    auth_headers: dict[str, str],
    other_auth_headers: dict[str, str],
    bot_headers: dict[str, str],
    create_category,
    create_transaction,
):
    # 1. Создаём операцию чужого пользователя
    cat2 = await create_category(other_auth_headers, name="Чужая")
    foreign_tx = await create_transaction(
        other_auth_headers,
        category_id=cat2["id"],
        amount="900.00",
        comment="Чужой обед",
    )

    # 2. Создаём операцию основного пользователя через бота
    cat1 = await create_category(auth_headers, name="Кофе")
    code = (await client.post("/telegram/link-code", headers=auth_headers)).json()[
        "code"
    ]
    await client.post(
        "/telegram/bot/link",
        json={"code": code, "chat_id": 100500, "username": "u1"},
        headers=bot_headers,
    )

    own_tx = (
        await client.post(
            "/telegram/bot/transactions",
            headers=bot_headers,
            json={
                "chat_id": 100500,
                "idempotency_key": "tg:100500:1",
                "category_id": cat1["id"],
                "amount": "250.00",
                "date": "2026-12-29T10:00:00+00:00",
                "comment": "Кофе",
                "type": "expense",
            },
        )
    ).json()

    # 3. Успешно меняем сумму своей операции
    ok = await client.patch(
        f"/telegram/bot/transactions/{own_tx['id']}",
        headers=bot_headers,
        json={"chat_id": 100500, "amount": "350.00"},
    )
    assert ok.status_code == 200
    assert Decimal(ok.json()["amount"]) == Decimal("350.00")

    # 4. Попытка изменить чужую операцию возвращает 404
    forbidden = await client.patch(
        f"/telegram/bot/transactions/{foreign_tx['id']}",
        headers=bot_headers,
        json={"chat_id": 100500, "amount": "1.00"},
    )
    assert forbidden.status_code == 404


async def test_bot_last_find_and_save_template(
    client: AsyncClient,
    auth_headers: dict[str, str],
    bot_headers: dict[str, str],
    create_category,
):
    cat = await create_category(auth_headers, name="Напитки")
    code = (await client.post("/telegram/link-code", headers=auth_headers)).json()[
        "code"
    ]
    await client.post(
        "/telegram/bot/link",
        json={"code": code, "chat_id": 200300, "username": "u2"},
        headers=bot_headers,
    )

    tx1 = (
        await client.post(
            "/telegram/bot/transactions",
            headers=bot_headers,
            json={
                "chat_id": 200300,
                "idempotency_key": "tg:200300:1",
                "category_id": cat["id"],
                "amount": "200.00",
                "date": "2026-12-29T09:00:00+00:00",
                "comment": "Кофе латте",
                "type": "expense",
            },
        )
    ).json()

    tx2 = (
        await client.post(
            "/telegram/bot/transactions",
            headers=bot_headers,
            json={
                "chat_id": 200300,
                "idempotency_key": "tg:200300:2",
                "category_id": cat["id"],
                "amount": "300.00",
                "date": "2026-12-29T11:00:00+00:00",
                "comment": "Кофе раф",
                "type": "expense",
            },
        )
    ).json()

    last_res = await client.get(
        "/telegram/bot/transactions",
        headers=bot_headers,
        params={"chat_id": 200300, "limit": 5},
    )
    assert last_res.status_code == 200
    assert [item["id"] for item in last_res.json()] == [tx2["id"], tx1["id"]]

    find_res = await client.get(
        "/telegram/bot/transactions/search",
        headers=bot_headers,
        params={"chat_id": 200300, "q": "кофе"},
    )
    assert find_res.status_code == 200
    body = find_res.json()
    assert body["total_count"] == 2
    assert Decimal(body["expense_total"]) == Decimal("500.00")

    tpl_res = await client.post(
        "/telegram/bot/templates/from-transaction",
        headers=bot_headers,
        json={"chat_id": 200300, "transaction_id": tx1["id"]},
    )
    assert tpl_res.status_code == 201
    assert tpl_res.json()["name"] == "Кофе латте"

    dup_tpl = await client.post(
        "/telegram/bot/templates/from-transaction",
        headers=bot_headers,
        json={"chat_id": 200300, "transaction_id": tx1["id"]},
    )
    assert dup_tpl.status_code in (400, 422)

    del_res = await client.delete(
        f"/telegram/bot/transactions/{tx1['id']}",
        headers=bot_headers,
        params={"chat_id": 200300},
    )
    assert del_res.status_code == 204


async def test_notification_settings_and_scheduler_flow(
    client: AsyncClient,
    auth_headers: dict[str, str],
    bot_headers: dict[str, str],
    create_category,
):
    cat = await create_category(auth_headers, name="Продукты")
    code = (await client.post("/telegram/link-code", headers=auth_headers)).json()[
        "code"
    ]
    await client.post(
        "/telegram/bot/link",
        json={"code": code, "chat_id": 500600, "username": "u3"},
        headers=bot_headers,
    )

    patch_res = await client.patch(
        "/telegram/notifications",
        headers=auth_headers,
        json={
            "timezone": "UTC",
            "notify_time": "21:00:00",
            "daily_summary_enabled": True,
            "weekly_summary_enabled": False,
            "empty_day_reminder_enabled": True,
            "recurring_reminder_enabled": True,
            "limit_warning_enabled": True,
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["timezone"] == "UTC"
    assert patch_res.json()["daily_summary_enabled"] is True

    now_utc = datetime.now(UTC)
    cur_month_str = now_utc.strftime("%Y-%m")
    tx_date_iso = (now_utc - timedelta(minutes=1)).isoformat()

    await client.put(
        "/budgets/overall",
        headers=auth_headers,
        params={"month": cur_month_str},
        json={"amount": "1000.00", "period_type": "month"},
    )
    await client.post(
        "/telegram/bot/transactions",
        headers=bot_headers,
        json={
            "chat_id": 500600,
            "idempotency_key": "tg:500600:cur1",
            "category_id": cat["id"],
            "amount": "850.00",
            "date": tx_date_iso,
            "comment": "Закупка",
            "type": "expense",
        },
    )

    # 1. Тик планировщика сегодня в 21:15 UTC (в окне notify_time)
    fake_now = now_utc.replace(hour=21, minute=15, second=0, microsecond=0)
    with patch("spendlog.services.telegram_notifications.datetime") as mock_dt:
        mock_dt.now.return_value = fake_now
        mock_dt.combine = datetime.combine
        pending_res = await client.get(
            "/telegram/bot/notifications/pending",
            headers=bot_headers,
        )

    assert pending_res.status_code == 200
    pending = pending_res.json()
    kinds = {item["kind"] for item in pending}
    assert "daily_summary" in kinds
    assert "limit_80" in kinds
    assert "empty_day" not in kinds

    # 2. Проверяем итог периода в 1-й день следующего месяца (1 января 2027, 21:15 UTC)
    next_period_first_day = datetime(2027, 1, 1, 21, 15, tzinfo=UTC)
    with patch("spendlog.services.telegram_notifications.datetime") as mock_dt:
        mock_dt.now.return_value = next_period_first_day
        mock_dt.combine = datetime.combine
        period_res = await client.get(
            "/telegram/bot/notifications/pending",
            headers=bot_headers,
        )
    period_kinds = {item["kind"] for item in period_res.json()}
    assert "period_summary" in period_kinds
