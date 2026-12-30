# POST /goals


async def test_create_goal_returns_201_and_goal(create_goal, auth_headers):
    goal = await create_goal(headers=auth_headers)
    assert goal["name"] == "Отпуск"
    assert goal["target_amount"] == "100000.00"
    assert goal["current_amount"] == "0.00"
    assert goal["progress_percent"] == "0.00"
    assert goal["average_rate"] is None
    assert goal["predicted_completion_date"] is None
    assert goal["status"] == "active"


async def test_create_goal_with_deadline(client, auth_headers):
    res = await client.post(
        "/goals",
        json={
            "name": "Отпуск",
            "target_amount": "100000.00",
            "deadline": "2027-06-01T00:00:00+00:00",
        },
        headers=auth_headers,
    )
    assert res.status_code == 201
    assert res.json()["deadline"] is not None


async def test_create_goal_empty_name_returns_422(client, auth_headers):
    res = await client.post(
        "/goals", json={"name": "", "target_amount": "100.00"}, headers=auth_headers
    )
    assert res.status_code == 422


async def test_create_goal_zero_target_returns_422(client, auth_headers):
    res = await client.post(
        "/goals", json={"name": "Отпуск", "target_amount": "0"}, headers=auth_headers
    )
    assert res.status_code == 422


async def test_create_goal_negative_target_returns_422(client, auth_headers):
    res = await client.post(
        "/goals",
        json={"name": "Отпуск", "target_amount": "-100.00"},
        headers=auth_headers,
    )
    assert res.status_code == 422


# GET /goals


async def test_list_goals_empty_returns_empty_list(client, auth_headers):
    res = await client.get("/goals", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


async def test_list_goals_returns_only_current_user_goals(
    client, auth_headers, other_auth_headers, create_goal
):
    await create_goal(headers=auth_headers)

    res = await client.get("/goals", headers=auth_headers)
    assert len(res.json()) == 1

    res_other = await client.get("/goals", headers=other_auth_headers)
    assert res_other.json() == []


async def test_list_goals_sorted_by_name(client, auth_headers, create_goal):
    await create_goal(headers=auth_headers, name="coffee")
    await create_goal(headers=auth_headers, name="auto")
    await create_goal(headers=auth_headers, name="salary")

    res = await client.get("/goals", headers=auth_headers)
    names = [g["name"] for g in res.json()]
    assert names == ["auto", "coffee", "salary"]


async def test_get_goal_by_id(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    res = await client.get(f"/goals/{goal['id']}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == goal["id"]


async def test_get_goal_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    res = await client.get(f"/goals/{goal['id']}", headers=other_auth_headers)
    assert res.status_code == 404


# PUT /goals/{id}


async def test_update_goal_name(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    res = await client.put(
        f"/goals/{goal['id']}", json={"name": "Новое имя"}, headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["name"] == "Новое имя"


async def test_update_goal_target_amount(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    res = await client.put(
        f"/goals/{goal['id']}",
        json={"target_amount": "50000.00"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["target_amount"] == "50000.00"


async def test_update_goal_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    res = await client.put(
        f"/goals/{goal['id']}", json={"name": "x"}, headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_update_goal_nonexistent_returns_404(client, auth_headers):
    res = await client.put("/goals/999999", json={"name": "x"}, headers=auth_headers)
    assert res.status_code == 404


# DELETE /goals/{id}


async def test_delete_goal_removes_from_db(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    res = await client.delete(f"/goals/{goal['id']}", headers=auth_headers)
    assert res.status_code == 204

    goals = await client.get("/goals", headers=auth_headers)
    assert goals.json() == []


async def test_delete_goal_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    res = await client.delete(f"/goals/{goal['id']}", headers=other_auth_headers)
    assert res.status_code == 404


async def test_delete_goal_nonexistent_returns_404(client, auth_headers):
    res = await client.delete("/goals/999999", headers=auth_headers)
    assert res.status_code == 404


# Contributions


async def test_add_contribution_updates_progress(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers, target_amount="100.00")
    res = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "50.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    assert res.status_code == 201

    updated = await client.get(f"/goals/{goal['id']}", headers=auth_headers)
    body = updated.json()
    assert body["current_amount"] == "50.00"
    assert body["progress_percent"] == "50.00"
    assert body["status"] == "active"


async def test_add_contribution_reaches_goal(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers, target_amount="100.00")
    await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "100.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    updated = await client.get(f"/goals/{goal['id']}", headers=auth_headers)
    assert updated.json()["status"] == "achieved"
    assert updated.json()["progress_percent"] == "100.00"


async def test_add_contribution_negative_within_current(
    client, auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers, target_amount="100.00")
    await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "100.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    res = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "-30.00", "date": "2026-11-02T12:00:00+00:00"},
        headers=auth_headers,
    )
    assert res.status_code == 201

    updated = await client.get(f"/goals/{goal['id']}", headers=auth_headers)
    assert updated.json()["current_amount"] == "70.00"


async def test_add_contribution_negative_exceeds_current_returns_400(
    client, auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers, target_amount="100.00")
    res = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "-10.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    assert res.status_code == 400


async def test_add_contribution_zero_returns_400(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    res = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "0", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    assert res.status_code == 400


async def test_add_contribution_other_user_goal_returns_404(
    client, auth_headers, other_auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    res = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "10.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=other_auth_headers,
    )
    assert res.status_code == 404


async def test_list_contributions(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers)
    await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "10.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "20.00", "date": "2026-11-02T12:00:00+00:00"},
        headers=auth_headers,
    )

    res = await client.get(f"/goals/{goal['id']}/contributions", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.json()) == 2


async def test_delete_contribution_updates_progress(client, auth_headers, create_goal):
    goal = await create_goal(headers=auth_headers, target_amount="100.00")
    created = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "50.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    contribution_id = created.json()["id"]

    res = await client.delete(
        f"/goals/{goal['id']}/contributions/{contribution_id}",
        headers=auth_headers,
    )
    assert res.status_code == 204

    updated = await client.get(f"/goals/{goal['id']}", headers=auth_headers)
    assert updated.json()["current_amount"] == "0.00"


async def test_delete_contribution_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    created = await client.post(
        f"/goals/{goal['id']}/contributions",
        json={"amount": "50.00", "date": "2026-11-01T12:00:00+00:00"},
        headers=auth_headers,
    )
    contribution_id = created.json()["id"]

    res = await client.delete(
        f"/goals/{goal['id']}/contributions/{contribution_id}",
        headers=other_auth_headers,
    )
    assert res.status_code == 404


async def test_delete_contribution_nonexistent_returns_404(
    client, auth_headers, create_goal
):
    goal = await create_goal(headers=auth_headers)
    res = await client.delete(
        f"/goals/{goal['id']}/contributions/999999", headers=auth_headers
    )
    assert res.status_code == 404
