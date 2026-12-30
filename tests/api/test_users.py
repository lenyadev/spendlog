import pytest


async def test_get_default_user_settings(client, auth_headers):
    response = await client.get("/users/me/settings", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["needs_percent"] == 50
    assert data["wants_percent"] == 30
    assert data["future_percent"] == 20


async def test_update_user_settings(client, auth_headers):
    res = await client.put(
        "/users/me/settings",
        json={
            "needs_percent": 60,
            "wants_percent": 20,
            "future_percent": 20,
            "period_start_day": 1,
        },
        headers=auth_headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["needs_percent"] == 60
    assert data["wants_percent"] == 20
    assert data["future_percent"] == 20

    edge_case = await client.put(
        "/users/me/settings",
        json={
            "needs_percent": 50,
            "wants_percent": 50,
            "future_percent": 0,
            "period_start_day": 1,
        },
        headers=auth_headers,
    )
    assert edge_case.status_code == 200
    get_edge_case = await client.get("/users/me/settings", headers=auth_headers)
    assert get_edge_case.status_code == 200
    edge_case_data = get_edge_case.json()
    assert edge_case_data["needs_percent"] == 50
    assert edge_case_data["wants_percent"] == 50
    assert edge_case_data["future_percent"] == 0


@pytest.mark.parametrize(
    "needs, wants, future",
    [
        (50, 30, 10),
        (60, 30, 20),
        (-10, 60, 50),
        (110, 0, -10),
    ],
)
async def test_update_user_settings_invalid_sum_returns_422(
    client, auth_headers, needs: int, wants: int, future: int
):
    res = await client.put(
        "/users/me/settings",
        headers=auth_headers,
        json={
            "needs_percent": needs,
            "wants_percent": wants,
            "future_percent": future,
            "period_start_day": 1,
        },
    )
    assert res.status_code == 422


async def test_allocation_report_uses_custom_user_settings(client, auth_headers):
    res = await client.put(
        "/users/me/settings",
        json={
            "needs_percent": 60,
            "wants_percent": 20,
            "future_percent": 20,
            "period_start_day": 1,
        },
        headers=auth_headers,
    )
    assert res.status_code == 200

    allocation_report = await client.get("/reports/allocation", headers=auth_headers)
    data = allocation_report.json()
    groups = {item["group"]: item["target_share"] for item in data["groups"]}
    assert groups["wants"] == "20.0"
    assert groups["needs"] == "60.0"
    assert groups["future"] == "20.0"
