async def test_create_recurring_payment(
    create_category, create_recurring_payment, auth_headers
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    assert recurring["name"] == "Аренда"
    assert recurring["is_active"] is True
    assert recurring["tags"] == []


async def test_create_recurring_payment_with_tags(
    create_category, create_tag, create_recurring_payment, auth_headers
):
    category = await create_category(auth_headers)
    tag = await create_tag(headers=auth_headers, name="жильё")
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"], tag_ids=[tag["id"]]
    )
    assert [t["name"] for t in recurring["tags"]] == ["жильё"]


async def test_list_recurring_payments_empty(client, auth_headers):
    res = await client.get("/recurring-payments", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


async def test_list_recurring_payments_returns_only_own(
    client, auth_headers, other_auth_headers, create_category, create_recurring_payment
):
    cat_a = await create_category(auth_headers)
    cat_b = await create_category(other_auth_headers)
    await create_recurring_payment(headers=auth_headers, category_id=cat_a["id"])
    await create_recurring_payment(headers=other_auth_headers, category_id=cat_b["id"])

    res = await client.get("/recurring-payments", headers=auth_headers)
    assert len(res.json()) == 1


async def test_get_recurring_payment(
    client, auth_headers, create_category, create_recurring_payment
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    res = await client.get(
        f"/recurring-payments/{recurring['id']}", headers=auth_headers
    )
    assert res.status_code == 200
    assert res.json()["id"] == recurring["id"]


async def test_get_recurring_payment_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_category, create_recurring_payment
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    res = await client.get(
        f"/recurring-payments/{recurring['id']}", headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_update_recurring_payment_pause(
    client, auth_headers, create_category, create_recurring_payment
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    res = await client.put(
        f"/recurring-payments/{recurring['id']}",
        json={"is_active": False},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["is_active"] is False


async def test_delete_recurring_payment(
    client, auth_headers, create_category, create_recurring_payment
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    res = await client.delete(
        f"/recurring-payments/{recurring['id']}", headers=auth_headers
    )
    assert res.status_code == 204

    listed = await client.get("/recurring-payments", headers=auth_headers)
    assert listed.json() == []


async def test_delete_recurring_payment_other_user_returns_404(
    client, auth_headers, other_auth_headers, create_category, create_recurring_payment
):
    category = await create_category(auth_headers)
    recurring = await create_recurring_payment(
        headers=auth_headers, category_id=category["id"]
    )
    res = await client.delete(
        f"/recurring-payments/{recurring['id']}", headers=other_auth_headers
    )
    assert res.status_code == 404


async def test_create_recurring_payment_foreign_category_returns_404(
    client, auth_headers, other_auth_headers, create_category
):
    category = await create_category(auth_headers)
    res = await client.post(
        "/recurring-payments",
        json={
            "name": "Аренда",
            "amount": "30000.00",
            "category_id": category["id"],
            "type": "expense",
            "frequency": "monthly",
            "next_due_date": "2026-12-01",
        },
        headers=other_auth_headers,
    )
    assert res.status_code == 404
