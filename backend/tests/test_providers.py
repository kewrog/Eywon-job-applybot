import json

def auth_headers(client):
    email = "prov_ui@example.com"
    password = "Passw0rd!23"
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_provider_connection_crud(client):
    headers = auth_headers(client)

    # Create
    body = {
        "provider_name": "openai",
        "account_label": "test-openai",
        "credentials": {"api_key": "sk-test-123"},
    }
    r = client.post("/api/v1/providers/", json=body, headers=headers)
    assert r.status_code == 200, r.text
    conn = r.json()
    assert conn["provider_name"] == "openai"
    assert conn["account_label"] == "test-openai"

    # List
    r = client.get("/api/v1/providers/", headers=headers)
    assert r.status_code == 200
    items = r.json()
    assert any(c["id"] == conn["id"] for c in items)

    # Test connection
    r = client.post("/api/v1/providers/test", params={"connection_id": conn["id"]}, headers=headers)
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_provider_policy_crud(client):
    headers = auth_headers(client)

    # Need a connection first
    body = {
        "provider_name": "openai",
        "account_label": "limits",
        "credentials": {"api_key": "sk-abc"},
    }
    conn = client.post("/api/v1/providers/", json=body, headers=headers).json()

    # Create policy
    policy_body = {
        "connection_id": conn["id"],
        "policy_type": "usage_limit",
        "policy_json": {"daily_tokens": 100000},
    }
    r = client.post("/api/v1/providers/policies", json=policy_body, headers=headers)
    assert r.status_code == 200

    # List policies
    r = client.get("/api/v1/providers/policies", params={"connection_id": conn["id"]}, headers=headers)
    assert r.status_code == 200
    policies = r.json()
    assert len(policies) >= 1
