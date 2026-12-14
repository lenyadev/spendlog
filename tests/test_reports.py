from datetime import UTC, datetime
from decimal import Decimal

import pytest
from httpx import Response

from spendlog.models.category import CategoryGroup
from spendlog.models.transaction import TransactionType


async def _get_report(client, headers, **params) -> Response:
    return await client.get("/reports/categories", params=params, headers=headers)


async def _get_allocation_report(client, headers, **params) -> Response:
    return await client.get("/reports/allocation", params=params, headers=headers)


async def test_empty_period(client, auth_headers):
    response = await _get_report(
        client, auth_headers, date_from="2024-11-01", date_to="2024-11-30"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert Decimal(body["total"]) == Decimal("0")


async def test_multiple_categories_ordered(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    rent = await create_category(auth_headers, "Rent")
    fun = await create_category(auth_headers, "Fun")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, 12, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "50.00",
        datetime(2024, 11, 6, 12, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        rent["id"],
        "500.00",
        datetime(2024, 11, 7, 12, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        fun["id"],
        "30.00",
        datetime(2024, 11, 8, 12, tzinfo=UTC).isoformat(),
    )

    response = await _get_report(
        client, auth_headers, date_from="2024-11-01", date_to="2024-11-30"
    )
    body = response.json()
    ids = sorted(item["category_id"] for item in body["items"])
    assert ids == [food["id"], rent["id"], fun["id"]]
    totals = {item["category_id"]: Decimal(item["total"]) for item in body["items"]}
    assert totals[food["id"]] == Decimal("150.00")
    assert totals[rent["id"]] == Decimal("500.00")
    assert totals[fun["id"]] == Decimal("30.00")
    assert Decimal(body["total"]) == Decimal("680.00")


async def test_default_both_types(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    salary = await create_category(auth_headers, "Salary")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="expense",
    )
    await create_transaction(
        auth_headers,
        salary["id"],
        "3000.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="income",
    )

    response = await _get_report(
        client, auth_headers, date_from="2024-11-01", date_to="2024-11-30"
    )
    body = response.json()
    assert Decimal(body["total"]) == Decimal("3100.00")
    totals = {item["category_id"]: Decimal(item["total"]) for item in body["items"]}
    assert totals == {food["id"]: Decimal("100.00"), salary["id"]: Decimal("3000.00")}


async def test_explicit_expense_only(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    salary = await create_category(auth_headers, "Salary")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="expense",
    )
    await create_transaction(
        auth_headers,
        salary["id"],
        "3000.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="income",
    )

    response = await _get_report(
        client,
        auth_headers,
        date_from="2024-11-01",
        date_to="2024-11-30",
        type="expense",
    )
    body = response.json()
    assert Decimal(body["total"]) == Decimal("100.00")
    assert [item["category_id"] for item in body["items"]] == [food["id"]]


async def test_income_only(auth_headers, create_category, create_transaction, client):
    food = await create_category(auth_headers, "Food")
    salary = await create_category(auth_headers, "Salary")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="expense",
    )
    await create_transaction(
        auth_headers,
        salary["id"],
        "3000.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
        type="income",
    )

    response = await _get_report(
        client,
        auth_headers,
        date_from="2024-11-01",
        date_to="2024-11-30",
        type="income",
    )
    body = response.json()
    assert Decimal(body["total"]) == Decimal("3000.00")
    assert len(body["items"]) == 1
    assert body["items"][0]["category_id"] == salary["id"]


async def test_period_boundaries(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    await create_transaction(
        auth_headers,
        food["id"],
        "10.00",
        datetime(2024, 11, 4, 23, 59, 59, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "20.00",
        datetime(2024, 11, 5, 0, 0, 0, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "30.00",
        datetime(2024, 11, 7, 12, 0, 0, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "40.00",
        datetime(2024, 11, 10, 23, 59, 59, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "50.00",
        datetime(2024, 11, 11, 0, 0, 0, tzinfo=UTC).isoformat(),
    )

    response = await _get_report(
        client, auth_headers, date_from="2024-11-05", date_to="2024-11-10"
    )
    body = response.json()
    assert Decimal(body["total"]) == Decimal("90.00")


async def test_empty_category_excluded(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    unused = await create_category(auth_headers, "Unused")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
    )

    response = await _get_report(
        client, auth_headers, date_from="2024-11-01", date_to="2024-11-30"
    )
    body = response.json()
    ids = [item["category_id"] for item in body["items"]]
    assert unused["id"] not in ids
    assert food["id"] in ids


async def test_other_user_isolated(
    auth_headers, other_auth_headers, create_category, create_transaction, client
):
    my_cat = await create_category(auth_headers, "Mine")
    other_cat = await create_category(other_auth_headers, "Theirs")
    await create_transaction(
        auth_headers,
        my_cat["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        other_auth_headers,
        other_cat["id"],
        "999.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
    )

    response = await _get_report(
        client, auth_headers, date_from="2024-11-01", date_to="2024-11-30"
    )
    body = response.json()
    ids = [item["category_id"] for item in body["items"]]
    assert ids == [my_cat["id"]]
    assert Decimal(body["total"]) == Decimal("100.00")


async def test_matches_transactions_list(
    auth_headers, create_category, create_transaction, client
):
    food = await create_category(auth_headers, "Food")
    rent = await create_category(auth_headers, "Rent")
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        datetime(2024, 11, 5, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "50.00",
        datetime(2024, 11, 6, tzinfo=UTC).isoformat(),
    )
    await create_transaction(
        auth_headers,
        rent["id"],
        "500.00",
        datetime(2024, 11, 7, tzinfo=UTC).isoformat(),
    )

    tx_response = await client.get(
        "/transactions",
        params={
            "limit": 100,
            "type": "expense",
            "date_from": "2024-11-01T00:00:00Z",
            "date_to": "2024-11-30T23:59:59Z",
        },
        headers=auth_headers,
    )
    assert tx_response.status_code == 200, tx_response.text
    tx_by_cat: dict[int, Decimal] = {}
    for tx in tx_response.json()["items"]:
        cid = tx["category_id"]
        tx_by_cat[cid] = tx_by_cat.get(cid, Decimal("0")) + Decimal(tx["amount"])

    report_response = await _get_report(
        client,
        auth_headers,
        date_from="2024-11-01",
        date_to="2024-11-30",
        type="expense",
    )
    report_by_cat = {
        item["category_id"]: Decimal(item["total"])
        for item in report_response.json()["items"]
    }
    assert report_by_cat == tx_by_cat


@pytest.mark.parametrize(
    "params",
    [
        {"date_from": "2024-11-10", "date_to": "2024-11-05"},
        {"date_from": "2024-11-01", "date_to": "2024-11-30", "type": "transfer"},
        {"date_from": "not-a-date", "date_to": "2024-11-30"},
    ],
)
async def test_invalid_params(client, auth_headers, params):
    response = await _get_report(client, auth_headers, **params)
    assert response.status_code == 422


async def test_unauthorized(client):
    response = await client.get(
        "/reports/categories",
        params={"date_from": "2024-11-01", "date_to": "2024-11-30"},
    )
    assert response.status_code == 401


async def test_allocation_report_calculates_shares_and_rounding(
    client, auth_headers, create_category, create_transaction
):
    salary = await create_category(auth_headers, "Salary", None)
    food = await create_category(auth_headers, "Food", CategoryGroup.NEEDS)
    gifts = await create_category(auth_headers, "Gifts", CategoryGroup.WANTS)
    savings = await create_category(auth_headers, "Savings", CategoryGroup.FUTURE)

    await create_transaction(
        headers=auth_headers,
        category_id=salary["id"],
        amount="10000.00",
        date="2026-05-10T12:00:00+00:00",
        type=TransactionType.INCOME,
    )
    await create_transaction(
        headers=auth_headers,
        category_id=food["id"],
        amount="333.33",
        date="2026-05-10T12:00:00+00:00",
    )
    await create_transaction(
        headers=auth_headers,
        category_id=gifts["id"],
        amount="255.55",
        date="2026-05-10T12:00:00+00:00",
    )
    await create_transaction(
        headers=auth_headers,
        category_id=savings["id"],
        amount="100.00",
        date="2026-05-10T12:00:00+00:00",
    )

    allocation_report_response = await _get_allocation_report(
        client, auth_headers, month="2026-05"
    )
    assert allocation_report_response.status_code == 200
    data = allocation_report_response.json()
    assert data["month"] == "2026-05"
    assert data["income"] == "10000.00"
    assert data["unallocated_amount"] == "0.00"
    assert data["unallocated_share"] == "0.0"

    groups = {g["group"]: g for g in data["groups"]}
    assert groups[CategoryGroup.NEEDS] == {
        "group": "needs",
        "amount": "333.33",
        "share": "3.3",
        "target_share": "50.0",
    }
    assert groups[CategoryGroup.WANTS] == {
        "group": "wants",
        "amount": "255.55",
        "share": "2.6",
        "target_share": "30.0",
    }
    assert groups[CategoryGroup.FUTURE] == {
        "group": "future",
        "amount": "100.00",
        "share": "1.0",
        "target_share": "20.0",
    }


async def test_allocation_report_without_income_returns_null_shares(
    client, auth_headers, create_category, create_transaction
):
    food = await create_category(auth_headers, "Food", CategoryGroup.NEEDS)

    await create_transaction(
        headers=auth_headers,
        category_id=food["id"],
        amount="2000.00",
        date="2026-05-10T12:00:00+00:00",
    )
    allocation_report = await _get_allocation_report(
        client, auth_headers, month="2026-05"
    )
    assert allocation_report.status_code == 200
    data = allocation_report.json()
    assert data["income"] == "0.00"
    assert data["unallocated_share"] is None
    for group in data["groups"]:
        assert group["share"] is None


async def test_allocation_report_includes_unallocated_expenses(
    client, auth_headers, create_category, create_transaction
):
    food = await create_category(auth_headers, "Food", None)
    await create_transaction(
        auth_headers,
        food["id"],
        "1000.00",
        type=TransactionType.INCOME,
        date="2026-05-10T12:00:00+00:00",
    )
    await create_transaction(
        auth_headers, food["id"], "250.00", date="2026-05-10T12:00:00+00:00"
    )

    allocation_report = await _get_allocation_report(
        client, auth_headers, month="2026-05"
    )
    assert allocation_report.status_code == 200
    data = allocation_report.json()
    assert data["unallocated_amount"] == "250.00"
    assert data["unallocated_share"] == "25.0"


async def test_allocation_report_month_boundaries_respect_timezone(
    client, auth_headers, create_category, create_transaction
):
    life = await create_category(auth_headers, "Life", CategoryGroup.NEEDS)
    await create_transaction(
        auth_headers,
        life["id"],
        "1000.00",
        date="2026-06-15T12:00:00+00:00",
        type=TransactionType.INCOME,
    )

    await create_transaction(
        auth_headers, life["id"], "100.00", date="2026-05-31T23:30:00+03:00"
    )
    await create_transaction(
        auth_headers, life["id"], "250.00", date="2026-06-01T00:30:00+03:00"
    )

    allocation_report_june = await _get_allocation_report(
        client, auth_headers, month="2026-06"
    )
    allocation_report_may = await _get_allocation_report(
        client, auth_headers, month="2026-05"
    )
    assert allocation_report_june.status_code == 200
    assert allocation_report_may.status_code == 200
    data_june = allocation_report_june.json()
    data_may = allocation_report_may.json()
    groups_june = {g["group"]: g for g in data_june["groups"]}
    groups_may = {g["group"]: g for g in data_may["groups"]}
    assert groups_june[CategoryGroup.NEEDS]["amount"] == "250.00"
    assert groups_june[CategoryGroup.NEEDS]["share"] == "25.0"
    assert groups_may[CategoryGroup.NEEDS]["amount"] == "100.00"


async def test_allocation_report_isolates_other_user_transactions(
    client, auth_headers, other_auth_headers, create_category, create_transaction
):
    food = await create_category(auth_headers, "Food", CategoryGroup.NEEDS)
    await create_transaction(
        auth_headers, food["id"], "100.00", date="2026-05-10T12:00:00+00:00"
    )
    await create_transaction(
        auth_headers,
        food["id"],
        "100.00",
        date="2026-05-10T12:00:00+00:00",
        type=TransactionType.INCOME,
    )

    user_allocation_report = await _get_allocation_report(
        client, auth_headers, month="2026-05"
    )
    other_user_allocation_report = await _get_allocation_report(
        client, other_auth_headers, month="2026-05"
    )
    assert user_allocation_report.status_code == 200
    assert other_user_allocation_report.status_code == 200

    other_user_report = other_user_allocation_report.json()
    groups_other_user = {g["group"]: g for g in other_user_report["groups"]}
    assert other_user_report["income"] == "0.00"
    assert groups_other_user[CategoryGroup.NEEDS]["amount"] == "0.00"


async def test_allocation_report_invalid_month_returns_422(client, auth_headers):
    allocation_report = await _get_allocation_report(
        client, auth_headers, month="2026-13"
    )
    assert allocation_report.status_code == 422
