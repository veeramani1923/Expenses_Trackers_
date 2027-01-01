from datetime import date

from services import cache, expense_service

MONTH = date.today().strftime("%Y-%m")


def setup_budget(client):
    user = {"name": "Test", "email": "cache@example.com", "password": "Test@12345"}
    client.post("/auth/register", json=user)
    res = client.post("/auth/login",
                      data={"username": user["email"], "password": user["password"]})
    headers = {"Authorization": f"Bearer {res.json()['access_token']}"}
    client.post("/budgets", headers=headers,
                json={"category": "Food", "month": MONTH, "limit_amount": 100})
    return headers


def add_expense(client, headers, amount):
    client.post("/expenses", headers=headers,
                json={"title": "Lunch", "amount": amount, "category": "Food",
                      "expense_date": date.today().isoformat()})


def test_cache_hit_and_clear(client):
    headers = setup_budget(client)
    url = f"/budgets/status?month={MONTH}"
    assert client.get(url, headers=headers).json()[0]["spent"] == 0

    # Change the cached value to prove the next call reads from the cache
    key = next(iter(cache.client.data))
    cache.client.data[key] = "[]"
    assert client.get(url, headers=headers).json() == []

    # Adding an expense must clear the cache
    add_expense(client, headers, 50)
    assert client.get(url, headers=headers).json()[0]["spent"] == 50


def test_only_one_email_when_exceeded(client):
    headers = setup_budget(client)
    add_expense(client, headers, 150)
    add_expense(client, headers, 10)
    assert expense_service.send_budget_email.apply_async.call_count == 1