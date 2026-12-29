from test_app import auth_header

BUDGET = {"category": "Food", "month": "2026-12", "limit_amount": 1000}


def add_food(client, headers, amount):
    return client.post("/expenses", headers=headers,
                       json={"title": "Meal", "amount": amount,
                             "category": "Food", "expense_date": "2026-12-10"})


def food_status(client, headers):
    return client.get("/budgets/status?month=2026-12", headers=headers).json()[0]["status"]


def test_duplicate_budget(client):
    headers = auth_header(client)
    assert client.post("/budgets", json=BUDGET, headers=headers).status_code == 201
    assert client.post("/budgets", json=BUDGET, headers=headers).status_code == 409


def test_limit_must_be_positive(client):
    headers = auth_header(client)
    response = client.post("/budgets", json={**BUDGET, "limit_amount": 0}, headers=headers)
    assert response.status_code == 422


def test_status_levels_and_warning(client):
    headers = auth_header(client)
    client.post("/budgets", json=BUDGET, headers=headers)

    add_food(client, headers, 799)
    assert food_status(client, headers) == "OK"
    add_food(client, headers, 1)        # total 800
    assert food_status(client, headers) == "WARNING"
    add_food(client, headers, 200)      # total 1000
    assert food_status(client, headers) == "WARNING"
    response = add_food(client, headers, 1)   # total 1001
    assert food_status(client, headers) == "EXCEEDED"
    assert response.status_code == 201
    assert response.json()["warning"] is not None


def test_other_users_budget_is_404(client):
    owner = auth_header(client, "a@example.com")
    other = auth_header(client, "b@example.com")
    budget_id = client.post("/budgets", json=BUDGET, headers=owner).json()["id"]
    assert client.put(f"/budgets/{budget_id}", json=BUDGET, headers=other).status_code == 404
    assert client.delete(f"/budgets/{budget_id}", headers=other).status_code == 404


def test_export_csv(client):
    headers = auth_header(client)
    add_food(client, headers, 100)
    response = client.get("/expenses/export?month=2026-12", headers=headers)
    assert response.status_code == 200
    assert "Meal" in response.text