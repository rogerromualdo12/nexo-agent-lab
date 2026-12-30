from fastapi.testclient import TestClient

from nexo.api.app import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_chat_requires_auth():
    response = client.post("/v1/chat", json={"message": "hola"})
    assert response.status_code == 401


def test_chat_policy():
    response = client.post(
        "/v1/chat",
        headers={"Authorization": "Bearer demo-analyst"},
        json={"message": "¿Puedo mandar el DNI de un cliente por WhatsApp?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["route"] == "policy"
    assert any(c["doc_id"] == "POL-PRIV-003" for c in body["citations"])


def test_mcp_lists_tools_by_role():
    advisor = client.post(
        "/mcp",
        headers={"Authorization": "Bearer demo-advisor"},
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    )
    names = {t["name"] for t in advisor.json()["result"]["tools"]}
    assert "lookup_case" not in names
    compliance = client.post(
        "/mcp",
        headers={"Authorization": "Bearer demo-compliance"},
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
    )
    names = {t["name"] for t in compliance.json()["result"]["tools"]}
    assert "lookup_case" in names


def test_admin_can_read_lineage():
    response = client.get("/v1/lineage", headers={"Authorization": "Bearer demo-admin"})
    assert response.status_code == 200
    assert response.json()["chunk_count"] > 0
