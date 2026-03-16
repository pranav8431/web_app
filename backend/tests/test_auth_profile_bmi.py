from backend.schemas.profile import calculate_bmi


def test_bmi_math():
    bmi = calculate_bmi(170, 70)
    assert bmi == 24.22


def test_auth_and_profile_flow(client):
    signup = client.post(
        "/api/auth/signup",
        json={"email": "demo@example.com", "password": "password123"},
    )
    assert signup.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": "demo@example.com", "password": "password123"},
    )
    assert login.status_code == 200
    tokens = login.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    profile = client.put(
        "/api/profile",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        json={"name": "Pranav", "age": 24, "height_cm": 172, "weight_kg": 68},
    )
    assert profile.status_code == 200
    body = profile.json()
    assert body["bmi"] == 22.99

    fetched = client.get(
        "/api/profile",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Pranav"


def test_refresh_and_logout(client):
    client.post(
        "/api/auth/signup",
        json={"email": "a@a.com", "password": "password123"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "a@a.com", "password": "password123"},
    )
    tokens = login.json()

    refresh = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refresh.status_code == 200

    logout = client.post("/api/auth/logout", json={"refresh_token": tokens["refresh_token"]})
    assert logout.status_code == 204

    refresh_again = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert refresh_again.status_code == 401
