import pytest


def auth_headers(token: str):
    return {"Authorization": f"Bearer {token}"}


def register_and_login(client):
    email = "user2@example.com"
    password = "password123"
    # register
    r = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    # allow already-exists in some runs
    assert r.status_code in (200, 201, 400)
    # login
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password}, headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 200
    tok = r.json()["access_token"]
    return email, password, tok


def test_twofa_setup_enable_disable(client):
    email, password, tok = register_and_login(client)

    # Setup 2FA (get secret and otpauth)
    r = client.post("/api/v1/auth/2fa/setup", headers=auth_headers(tok))
    assert r.status_code == 200
    data = r.json()
    assert "secret" in data and "otpauth_url" in data

    # Generate current code using pyotp
    try:
        import pyotp
    except Exception:
        pytest.skip("pyotp not installed in test env")
    totp = pyotp.TOTP(data["secret"])
    code = totp.now()

    # Enable
    r = client.post(f"/api/v1/auth/2fa/enable?code={code}", headers=auth_headers(tok))
    assert r.status_code == 200
    assert r.json()["enabled"] is True

    # Login requires 2FA now: should get two_factor_required without code
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password}, headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 401
    assert r.json()["detail"] in ("two_factor_required", "two_factor_invalid")

    # Login with code via password suffix
    code2 = totp.now()
    r = client.post("/api/v1/auth/login", data={"username": email, "password": f"{password}::{code2}"}, headers={"Content-Type": "application/x-www-form-urlencoded"})
    assert r.status_code == 200
    assert "access_token" in r.json()

    # Disable
    code3 = totp.now()
    r = client.post(f"/api/v1/auth/2fa/disable?code={code3}", headers=auth_headers(tok))
    assert r.status_code == 200
    assert r.json()["enabled"] is False


def test_telemetry_stats_empty(client):
    email, password, tok = register_and_login(client)
    r = client.get("/api/v1/telemetry/stats", headers=auth_headers(tok))
    assert r.status_code == 200
    js = r.json()
    assert "series" in js and isinstance(js["series"], list)
