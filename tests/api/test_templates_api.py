# POST /templates


async def test_create_template_returns_201_and_template(
    create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="кофе"
    )
    assert template["name"] == "кофе"
    assert template["category_id"] == category["id"]
    assert "id" in template


async def test_create_template_persists_in_db(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(headers=auth_headers, category_id=category["id"])

    res = await client.get("/templates", headers=auth_headers)
    assert res.status_code == 200
    assert any(t["id"] == template["id"] for t in res.json())


async def test_create_template_with_tags(
    client, create_category, create_tag, create_template, auth_headers
):
    category = await create_category(auth_headers)
    tag = await create_tag(headers=auth_headers, name="кофе")
    template = await create_template(
        headers=auth_headers, category_id=category["id"], tag_ids=[tag["id"]]
    )
    assert len(template["tags"]) == 1
    assert template["tags"][0]["name"] == "кофе"


async def test_create_template_duplicate_same_case_returns_conflict(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    await create_template(headers=auth_headers, category_id=category["id"], name="кофе")

    res = await client.post(
        "/templates",
        json={"name": "кофе", "category_id": category["id"], "type": "expense"},
        headers=auth_headers,
    )
    assert res.status_code == 409


async def test_create_template_duplicate_different_case_returns_conflict(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    await create_template(headers=auth_headers, category_id=category["id"], name="кофе")

    res = await client.post(
        "/templates",
        json={"name": "Кофе", "category_id": category["id"], "type": "expense"},
        headers=auth_headers,
    )
    assert res.status_code == 409


async def test_create_template_empty_name_returns_422(
    client, create_category, auth_headers
):
    category = await create_category(auth_headers)
    res = await client.post(
        "/templates",
        json={"name": "", "category_id": category["id"], "type": "expense"},
        headers=auth_headers,
    )
    assert res.status_code == 422


async def test_create_template_whitespace_only_name_returns_400(
    client, create_category, auth_headers
):
    category = await create_category(auth_headers)
    res = await client.post(
        "/templates",
        json={"name": "   ", "category_id": category["id"], "type": "expense"},
        headers=auth_headers,
    )
    assert res.status_code == 400


async def test_create_template_name_too_long_returns_422(
    client, create_category, auth_headers
):
    category = await create_category(auth_headers)
    res = await client.post(
        "/templates",
        json={"name": "a" * 101, "category_id": category["id"], "type": "expense"},
        headers=auth_headers,
    )
    assert res.status_code == 422


async def test_create_template_with_other_user_category_returns_404(
    client, create_category, auth_headers, other_auth_headers
):
    category = await create_category(auth_headers)
    res = await client.post(
        "/templates",
        json={"name": "кофе", "category_id": category["id"], "type": "expense"},
        headers=other_auth_headers,
    )
    assert res.status_code == 404


async def test_create_template_same_name_different_users_allowed(
    create_category, create_template, auth_headers, other_auth_headers
):
    category_a = await create_category(auth_headers)
    category_b = await create_category(other_auth_headers)

    await create_template(
        headers=auth_headers, category_id=category_a["id"], name="кофе"
    )
    await create_template(
        headers=other_auth_headers, category_id=category_b["id"], name="кофе"
    )


# GET /templates


async def test_list_templates_empty_returns_empty_list(client, auth_headers):
    res = await client.get("/templates", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


async def test_list_templates_returns_only_current_user_templates(
    client, create_category, create_template, auth_headers, other_auth_headers
):
    category = await create_category(auth_headers)
    await create_template(headers=auth_headers, category_id=category["id"], name="кофе")

    res = await client.get("/templates", headers=auth_headers)
    assert len(res.json()) == 1

    res_other = await client.get("/templates", headers=other_auth_headers)
    assert res_other.json() == []


async def test_list_templates_sorted_by_name(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    for name in ["coffee", "salary", "auto", "products", "other", "important"]:
        await create_template(
            headers=auth_headers, category_id=category["id"], name=name
        )

    res = await client.get("/templates", headers=auth_headers)
    assert res.status_code == 200
    names = [t["name"] for t in res.json()]
    assert names == ["auto", "coffee", "important", "other", "products", "salary"]


async def test_get_template_by_id(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="кофе"
    )

    res = await client.get(f"/templates/{template['id']}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == template["id"]


async def test_get_template_other_user_returns_404(
    client, create_category, create_template, auth_headers, other_auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="кофе"
    )

    res = await client.get(f"/templates/{template['id']}", headers=other_auth_headers)
    assert res.status_code == 404


# PUT /templates/{id}


async def test_update_template_returns_200_and_new_name(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="кофе"
    )

    res = await client.put(
        f"/templates/{template['id']}", json={"name": "чай"}, headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["name"] == "чай"


async def test_update_template_duplicate_name_returns_409(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    await create_template(headers=auth_headers, category_id=category["id"], name="кофе")
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="чай"
    )

    res = await client.put(
        f"/templates/{template['id']}", json={"name": "кофе"}, headers=auth_headers
    )
    assert res.status_code == 409


async def test_update_template_other_user_returns_404(
    client, create_category, create_template, auth_headers, other_auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category["id"], name="кофе"
    )

    res = await client.put(
        f"/templates/{template['id']}", json={"name": "чай"}, headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_update_template_nonexistent_returns_404(client, auth_headers):
    res = await client.put(
        "/templates/999999", json={"name": "чай"}, headers=auth_headers
    )
    assert res.status_code == 404


async def test_update_template_with_other_user_category_returns_404(
    client, create_category, create_template, auth_headers, other_auth_headers
):
    category_a = await create_category(auth_headers)
    template = await create_template(
        headers=auth_headers, category_id=category_a["id"], name="кофе"
    )
    category_b = await create_category(other_auth_headers)

    res = await client.put(
        f"/templates/{template['id']}",
        json={"category_id": category_b["id"]},
        headers=auth_headers,
    )
    assert res.status_code == 404


# DELETE /templates/{id}


async def test_delete_template_removes_from_db(
    client, create_category, create_template, auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(headers=auth_headers, category_id=category["id"])

    res = await client.delete(f"/templates/{template['id']}", headers=auth_headers)
    assert res.status_code == 204

    templates = await client.get("/templates", headers=auth_headers)
    assert templates.json() == []


async def test_delete_template_other_user_returns_404(
    client, create_category, create_template, auth_headers, other_auth_headers
):
    category = await create_category(auth_headers)
    template = await create_template(headers=auth_headers, category_id=category["id"])

    res = await client.delete(
        f"/templates/{template['id']}", headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_delete_template_nonexistent_returns_404(client, auth_headers):
    res = await client.delete("/templates/999999", headers=auth_headers)
    assert res.status_code == 404
