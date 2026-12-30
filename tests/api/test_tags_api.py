# POST /tags


async def test_create_tag_returns_201_and_tag(create_tag, auth_headers):
    tag = await create_tag(headers=auth_headers)
    assert tag["name"] == "кофе"
    assert "id" in tag


async def test_create_tag_persists_in_db(client, create_tag, auth_headers):
    tag = await create_tag(headers=auth_headers)
    tag_id = tag["id"]

    res = await client.get("/tags", headers=auth_headers)
    assert res.status_code == 200
    assert any(t["id"] == tag_id for t in res.json())


async def test_create_tag_duplicate_same_case_returns_conflict(
    client, create_tag, auth_headers
):
    await create_tag(headers=auth_headers)

    res = await client.post("/tags", json={"name": "кофе"}, headers=auth_headers)
    assert res.status_code == 409


async def test_create_tag_duplicate_different_case_returns_conflict(
    client, create_tag, auth_headers
):
    await create_tag(name="кофе", headers=auth_headers)

    res = await client.post("/tags", json={"name": "Кофе"}, headers=auth_headers)
    assert res.status_code == 409


async def test_create_tag_empty_name_returns_422(client, auth_headers):
    res = await client.post("/tags", json={"name": ""}, headers=auth_headers)
    assert res.status_code == 422


async def test_create_tag_whitespace_only_name_returns_400(client, auth_headers):
    res = await client.post("/tags", json={"name": "   "}, headers=auth_headers)
    assert res.status_code == 400


async def test_create_tag_name_too_long_returns_422(client, auth_headers):
    res = await client.post(
        "/tags",
        json={"name": "CoffeeCoffeeCoffeeCoffeeCoffeeCoffeeCoffeeCoffee"},
        headers=auth_headers,
    )
    assert res.status_code == 422


async def test_create_tag_same_name_different_users_allowed(
    create_tag, auth_headers, other_auth_headers
):
    await create_tag(name="кофе", headers=auth_headers)
    await create_tag(name="кофе", headers=other_auth_headers)


# GET /tags


async def test_list_tags_empty_returns_empty_list(client, auth_headers):
    res = await client.get("/tags", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


async def test_list_tags_returns_only_current_user_tags(
    client, create_tag, auth_headers, other_auth_headers
):
    await create_tag(name="кофе", headers=auth_headers)

    res = await client.get("/tags", headers=auth_headers)
    assert len(res.json()) == 1

    res_other = await client.get("/tags", headers=other_auth_headers)
    assert res_other.json() == []


async def test_list_tags_sorted_by_name(client, auth_headers, create_tag):
    await create_tag(headers=auth_headers, name="coffee")
    await create_tag(headers=auth_headers, name="salary")
    await create_tag(headers=auth_headers, name="auto")
    await create_tag(headers=auth_headers, name="products")
    await create_tag(headers=auth_headers, name="other")
    await create_tag(headers=auth_headers, name="important")

    res = await client.get("/tags", headers=auth_headers)
    assert res.status_code == 200
    names = [t["name"] for t in res.json()]
    assert names == ["auto", "coffee", "important", "other", "products", "salary"]


# PATCH /tags/{id}


async def test_update_tag_returns_200_and_new_name(client, auth_headers, create_tag):
    tag = await create_tag(name="кофе", headers=auth_headers)
    tag_id = tag["id"]

    res = await client.patch(
        f"/tags/{tag_id}", json={"name": "чай"}, headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["name"] == "чай"


async def test_update_tag_persists_in_db(client, auth_headers, create_tag):
    tag = await create_tag(name="кофе", headers=auth_headers)
    tag_id = tag["id"]

    res = await client.patch(
        f"/tags/{tag_id}", json={"name": "чай"}, headers=auth_headers
    )
    assert res.status_code == 200

    tags = (await client.get("/tags", headers=auth_headers)).json()
    assert any(t["id"] == tag_id and t["name"] == "чай" for t in tags)


async def test_update_tag_duplicate_name_returns_409(client, auth_headers, create_tag):
    await create_tag(name="кофе", headers=auth_headers)
    tag = await create_tag(name="чай", headers=auth_headers)

    res = await client.patch(
        f"/tags/{tag['id']}", json={"name": "кофе"}, headers=auth_headers
    )
    assert res.status_code == 409

    tags = (await client.get("/tags", headers=auth_headers)).json()
    assert any(t["name"] == "чай" for t in tags)
    assert sum(1 for t in tags if t["name"] == "кофе") == 1


async def test_update_tag_duplicate_different_case_returns_409(
    client, auth_headers, create_tag
):
    await create_tag(name="кофе", headers=auth_headers)
    tag = await create_tag(name="чай", headers=auth_headers)

    res = await client.patch(
        f"/tags/{tag['id']}", json={"name": "Кофе"}, headers=auth_headers
    )
    assert res.status_code == 409


async def test_update_tag_same_name_different_case_allowed(
    client, auth_headers, create_tag
):
    tag = await create_tag(name="Кофе", headers=auth_headers)

    res = await client.patch(
        f"/tags/{tag['id']}", json={"name": "кофе"}, headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["name"] == "кофе"


async def test_update_tag_other_user_tag_returns_404(
    client, auth_headers, create_tag, other_auth_headers
):
    user_tag = await create_tag(name="кофе", headers=auth_headers)

    res = await client.patch(
        f"/tags/{user_tag['id']}", json={"name": "чай"}, headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_update_tag_nonexistent_returns_404(client, auth_headers):
    res = await client.patch(
        "/tags/9999999", json={"name": "чай"}, headers=auth_headers
    )
    assert res.status_code == 404


async def test_update_tag_empty_name_returns_422(client, auth_headers, create_tag):
    tag = await create_tag(name="кофе", headers=auth_headers)
    tag_id = tag["id"]

    res = await client.patch(f"/tags/{tag_id}", json={"name": ""}, headers=auth_headers)
    assert res.status_code == 422


async def test_update_tag_whitespace_only_name_returns_400(
    client, auth_headers, create_tag
):
    tag = await create_tag(name="кофе", headers=auth_headers)
    tag_id = tag["id"]

    res = await client.patch(
        f"/tags/{tag_id}", json={"name": "   "}, headers=auth_headers
    )
    assert res.status_code == 400


# DELETE /tags/{id}


async def test_delete_tag_removes_from_db(client, auth_headers, create_tag):
    tag = await create_tag(headers=auth_headers)
    tag_id = tag["id"]

    res = await client.delete(f"/tags/{tag_id}", headers=auth_headers)
    assert res.status_code == 204

    tags = await client.get("/tags", headers=auth_headers)
    assert tags.json() == []


async def test_delete_tag_other_user_tag_returns_404(
    client, auth_headers, other_auth_headers, create_tag
):
    tag = await create_tag(headers=auth_headers)
    tag_id = tag["id"]

    res = await client.delete(f"/tags/{tag_id}", headers=other_auth_headers)
    assert res.status_code == 404


async def test_delete_tag_nonexistent_returns_404(client, auth_headers, create_tag):
    await create_tag(headers=auth_headers)

    res = await client.delete("/tags/999999", headers=auth_headers)
    assert res.status_code == 404
