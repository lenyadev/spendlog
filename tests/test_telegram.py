import pytest
from httpx import AsyncClient

from spendlog.core.settings import get_settings


@pytest.fixture
def bot_headers() -> dict[str, str]:
    return {"X-Bot-Secret": get_settings().bot_api_secret}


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

    # 1. Статус до привязки
    status_res = await client.get("/telegram/status", headers=auth_headers)
    assert status_res.status_code == 200
    assert status_res.json() == {"linked": False, "username": None}

    # 2. Генерация кода
    code_res = await client.post("/telegram/link-code", headers=auth_headers)
    assert code_res.status_code == 201
    code = code_res.json()["code"]

    # 3. Привязка со стороны бота
    link_res = await client.post(
        "/telegram/bot/link",
        json={"code": code, "chat_id": 555777, "username": "test_bot_user"},
        headers=bot_headers,
    )
    assert link_res.status_code == 204

    # 4. Проверка статуса в вебе
    status_after = await client.get("/telegram/status", headers=auth_headers)
    assert status_after.json() == {"linked": True, "username": "test_bot_user"}

    # 5. Получение категорий ботом
    cats_res = await client.get(
        "/telegram/bot/categories",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert cats_res.status_code == 200
    assert any(c["id"] == category["id"] for c in cats_res.json())

    # 6. Создание операции + проверка идемпотентности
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

    # 7. Отмена последней операции
    undo_res = await client.delete(
        "/telegram/bot/transactions/last",
        params={"chat_id": 555777},
        headers=bot_headers,
    )
    assert undo_res.status_code == 200
    assert undo_res.json()["id"] == tx1.json()["id"]

    # 8. Отвязка из веба
    unlink_res = await client.delete("/telegram/link", headers=auth_headers)
    assert unlink_res.status_code == 204
