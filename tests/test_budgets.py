from datetime import UTC, datetime
from decimal import Decimal

from httpx import AsyncClient, Response


async def _get_budgets(client: AsyncClient, headers, **params) -> Response:
    return await client.get("/budgets", params=params, headers=headers)


async def _put_overall(client: AsyncClient, headers, amount, **params) -> Response:
    return await client.put(
        "/budgets/overall", json={"amount": amount}, params=params, headers=headers
    )


async def _put_category(
    client: AsyncClient, headers, category_id, amount, **params
) -> Response:
    return await client.put(
        f"/budgets/categories/{category_id}",
        json={"amount": amount},
        params=params,
        headers=headers,
    )


async def _delete_overall(client: AsyncClient, headers, **params) -> Response:
    return await client.delete("/budgets/overall", params=params, headers=headers)


async def _delete_category(
    client: AsyncClient, headers, category_id, **params
) -> Response:
    return await client.delete(
        f"/budgets/categories/{category_id}", params=params, headers=headers
    )


async def test_budgets_empty(client, auth_headers):
    response = await _get_budgets(client, auth_headers, month="2024-11")
    assert response.status_code == 200
    assert response.json() == {
        "month": "2024-11",
        "overall": None,
        "categories": [],
    }


async def test_budgets_overview_and_category_spent(
    client, auth_headers, create_category, create_transaction
):
    food = await create_category(auth_headers, "Food")
    car = await create_category(auth_headers, "Car")
    salary = await create_category(auth_headers, "Salary")

    # Расходы в целевом месяце
    await create_transaction(
        auth_headers,
        food["id"],
        "300.00",
        datetime(2024, 11, 10, 12, tzinfo=UTC).isoformat(),
        type="expense",
    )
    await create_transaction(
        auth_headers,
        car["id"],
        "200.00",
        datetime(2024, 11, 15, 12, tzinfo=UTC).isoformat(),
        type="expense",
    )
    # Доход и расход в другом месяце не должны учитываться в spent
    await create_transaction(
        auth_headers,
        salary["id"],
        "5000.00",
        datetime(2024, 11, 15, 12, tzinfo=UTC).isoformat(),
        type="income",
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "999.00",
        datetime(2024, 10, 25, 12, tzinfo=UTC).isoformat(),
        type="expense",
    )

    res_overall = await _put_overall(client, auth_headers, "1000.00", month="2024-11")
    assert res_overall.status_code == 200

    res_food = await _put_category(
        client, auth_headers, food["id"], "400.00", month="2024-11"
    )
    assert res_food.status_code == 200
    food_item = res_food.json()
    assert food_item["category_id"] == food["id"]
    assert food_item["category_name"] == "Food"
    assert Decimal(str(food_item["limit"])) == Decimal("400.00")
    assert Decimal(str(food_item["spent"])) == Decimal("300.00")
    assert Decimal(str(food_item["remaining"])) == Decimal("100.00")
    assert Decimal(str(food_item["percent_used"])) == Decimal("75")

    response = await _get_budgets(client, auth_headers, month="2024-11")
    assert response.status_code == 200
    body = response.json()

    assert body["month"] == "2024-11"
    assert Decimal(str(body["overall"]["limit"])) == Decimal("1000.00")
    assert Decimal(str(body["overall"]["spent"])) == Decimal("500.00")
    assert Decimal(str(body["overall"]["remaining"])) == Decimal("500.00")
    assert Decimal(str(body["overall"]["percent_used"])) == Decimal("50")

    # В categories попадают только категории с установленным лимитом
    assert len(body["categories"]) == 1
    assert body["categories"][0]["category_id"] == food["id"]
    assert Decimal(str(body["categories"][0]["spent"])) == Decimal("300.00")


async def test_budgets_uniqueness_upsert_no_duplicates(
    client, auth_headers, create_category
):
    food = await create_category(auth_headers, "Food")

    # Повторный PUT общего лимита (category_id=NULL) не создает дублей
    first_overall = await _put_overall(client, auth_headers, "1000.00", month="2024-11")
    second_overall = await _put_overall(
        client, auth_headers, "1500.00", month="2024-11"
    )
    assert first_overall.status_code == 200
    assert second_overall.status_code == 200
    assert first_overall.json()["id"] == second_overall.json()["id"]

    # Повторный PUT лимита категории не создает дублей
    first_cat = await _put_category(
        client, auth_headers, food["id"], "300.00", month="2024-11"
    )
    second_cat = await _put_category(
        client, auth_headers, food["id"], "500.00", month="2024-11"
    )
    assert first_cat.status_code == 200
    assert second_cat.status_code == 200
    assert first_cat.json()["id"] == second_cat.json()["id"]

    overview = (await _get_budgets(client, auth_headers, month="2024-11")).json()
    assert Decimal(str(overview["overall"]["limit"])) == Decimal("1500.00")
    assert len(overview["categories"]) == 1
    assert Decimal(str(overview["categories"][0]["limit"])) == Decimal("500.00")


async def test_budgets_user_isolation(
    client, auth_headers, other_auth_headers, create_category
):
    # Подставьте актуальное имя фикстуры второго пользователя из conftest.py
    food_user1 = await create_category(auth_headers, "Food")
    await _put_overall(client, auth_headers, "1000.00", month="2024-11")
    await _put_category(
        client, auth_headers, food_user1["id"], "400.00", month="2024-11"
    )

    # Второй пользователь не видит лимиты первого
    res_user2 = await _get_budgets(client, other_auth_headers, month="2024-11")
    assert res_user2.status_code == 200
    assert res_user2.json() == {
        "month": "2024-11",
        "overall": None,
        "categories": [],
    }

    # Второй пользователь не может повесить лимит на категорию первого (404)
    res_forbidden_cat = await _put_category(
        client, other_auth_headers, food_user1["id"], "200.00", month="2024-11"
    )
    assert res_forbidden_cat.status_code == 404

    # Второй пользователь не может удалить лимит первого (404)
    res_del_overall = await _delete_overall(client, other_auth_headers, month="2024-11")
    assert res_del_overall.status_code == 404

    res_del_cat = await _delete_category(
        client, other_auth_headers, food_user1["id"], month="2024-11"
    )
    assert res_del_cat.status_code == 404


async def test_budgets_delete_and_not_found(client, auth_headers, create_category):
    food = await create_category(auth_headers, "Food")
    await _put_overall(client, auth_headers, "1000.00", month="2024-11")
    await _put_category(client, auth_headers, food["id"], "500.00", month="2024-11")

    assert (
        await _delete_category(client, auth_headers, food["id"], month="2024-11")
    ).status_code == 204
    assert (
        await _delete_category(client, auth_headers, food["id"], month="2024-11")
    ).status_code == 404

    assert (
        await _delete_overall(client, auth_headers, month="2024-11")
    ).status_code == 204
    assert (
        await _delete_overall(client, auth_headers, month="2024-11")
    ).status_code == 404
