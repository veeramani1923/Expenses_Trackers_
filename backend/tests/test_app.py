EXPENSE = {"title": "Bus Ticket", "amount": 1220, "category": "Travel", "expense_date": "2026-12-27"}


def register(client, email="a@example.com"):
    return client.post("/auth/register",
                       json={"name": "Test", "email": email, "password": "Password@123"})


def login(client, email="a@example.com", password="Password@123"):
    return client.post("/auth/login", data={"username": email, "password": password})


def auth_header(client, email="a@example.com"):
    register(client, email)
    token = login(client, email).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_login_success(client):
    register(client)
    assert login(client).status_code == 200


def test_login_wrong_password(client):
    register(client)
    assert login(client, password="wrong-password").status_code == 401


def test_duplicate_email(client):
    register(client)
    assert register(client).status_code == 409


def test_no_token(client):
    assert client.get("/expenses").status_code == 401


def test_logout_revokes_token(client):
    headers = auth_header(client)
    assert client.post("/auth/logout", headers=headers).status_code == 200
    assert client.get("/auth/me", headers=headers).status_code == 401


def test_other_user_gets_404(client):
    owner = auth_header(client, "a@example.com")
    other = auth_header(client, "b@example.com")
    expense_id = client.post("/expenses", json=EXPENSE, headers=owner).json()["id"]
    assert client.get(f"/expenses/{expense_id}", headers=other).status_code == 404


def test_pagination(client):
    headers = auth_header(client)
    for _ in range(3):
        client.post("/expenses", json=EXPENSE, headers=headers)
    data = client.get("/expenses?limit=2", headers=headers).json()
    assert len(data["items"]) == 2
    assert data["total"] == 3


def test_limit_above_50(client):
    headers = auth_header(client)
    assert client.get("/expenses?limit=51", headers=headers).status_code == 422


def test_invalid_sort_by(client):
    headers = auth_header(client)
    assert client.get("/expenses?sort_by=user_id", headers=headers).status_code == 422