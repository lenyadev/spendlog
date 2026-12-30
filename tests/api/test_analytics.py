from datetime import UTC, datetime, timedelta

from httpx import Response

from spendlog.domain import budget
from spendlog.models.category import CategoryGroup
from spendlog.models.transaction import TransactionType


async def _get_comparison(client, headers) -> Response:
    return await client.get("/analytics/comparison", headers=headers)


async def test_comparison_empty_previous_period(
    client, auth_headers, create_category, create_transaction
):
    now = datetime.now(UTC)
    food = await create_category(auth_headers, "Food", group=CategoryGroup.NEEDS)
    await create_transaction(auth_headers, food["id"], "200.00", now.isoformat())

    comparison = await _get_comparison(client, auth_headers)
    body = comparison.json()
    assert comparison.status_code == 200
    assert body["previous_amount"] == "0.00"
    assert body["delta_percent"] is None
    assert body["categories"][0]["delta_percent"] is None


async def test_comparison_deltas_and_top_5(
    client, auth_headers, create_category, create_transaction
):
    food = await create_category(auth_headers, "Food", CategoryGroup.NEEDS)
    rent = await create_category(auth_headers, "Rent", CategoryGroup.NEEDS)

    start, _ = budget.period_bounds(1)
    current_date = start + timedelta(hours=1)
    prev_date = start - timedelta(days=5)
    await create_transaction(
        auth_headers, food["id"], "100.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, food["id"], "200.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, food["id"], "300.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, rent["id"], "400.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, rent["id"], "500.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, rent["id"], "600.00", current_date.isoformat()
    )
    await create_transaction(auth_headers, food["id"], "500.00", prev_date.isoformat())

    comparison = await _get_comparison(client, auth_headers)
    body = comparison.json()
    assert len(body["top_expenses"]) == 5
    assert [item["amount"] for item in body["top_expenses"]] == [
        "600.00",
        "500.00",
        "400.00",
        "300.00",
        "200.00",
    ]
    assert body["delta_amount"] == "1600.00"
    assert body["delta_percent"] == "320.0"


async def test_comparison_insights_appear_and_disappear(
    client, auth_headers, create_category, create_transaction
):
    start, _ = budget.period_bounds(1)
    current_date = start + timedelta(hours=1)

    food = await create_category(auth_headers, "Food", CategoryGroup.NEEDS)
    cinema = await create_category(auth_headers, "Cinema", CategoryGroup.WANTS)
    await create_transaction(
        auth_headers,
        cinema["id"],
        "1000.00",
        current_date.isoformat(),
        type=TransactionType.INCOME,
    )
    await create_transaction(
        auth_headers, cinema["id"], "400.00", current_date.isoformat()
    )

    comparison = await _get_comparison(client, auth_headers)
    body = comparison.json()
    assert body["insights"][0]["code"] == "group_share_exceeded"

    await create_transaction(
        auth_headers,
        cinema["id"],
        "1000.00",
        current_date.isoformat(),
        type=TransactionType.INCOME,
    )
    await create_transaction(
        auth_headers, food["id"], "300.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, food["id"], "300.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, food["id"], "300.00", current_date.isoformat()
    )
    await create_transaction(
        auth_headers, cinema["id"], "100.00", current_date.isoformat()
    )

    comparison = await _get_comparison(client, auth_headers)
    body = comparison.json()
    assert body["insights"] == []


async def test_comparison_isolates_other_user(
    client, auth_headers, other_auth_headers, create_category, create_transaction
):
    await create_category(auth_headers, "Food")
    rent = await create_category(other_auth_headers, "Rent")
    await create_transaction(other_auth_headers, rent["id"], "500.00")

    analytics = await _get_comparison(client, auth_headers)
    body = analytics.json()
    assert body["current_amount"] == "0.00"
    assert body["categories"] == []


async def test_comparison_unauthorized(client):
    comparison = await _get_comparison(client, headers={})
    assert comparison.status_code == 401
