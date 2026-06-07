import pytest


@pytest.mark.asyncio
async def test_health_liveness(client):
    r = await client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_api_root(client):
    r = await client.get("/api")
    assert r.status_code == 200
    assert "NordReview" in r.json()["message"]


@pytest.mark.asyncio
async def test_nav_demo(client):
    r = await client.get("/api/nav/demo")
    assert r.status_code == 200
    data = r.json()
    assert data["module"] == "M-001"
    assert data["openUrl"] == "/doc/demo"


@pytest.mark.asyncio
async def test_nav_unknown_token(client):
    r = await client.get("/api/nav/unknown-token-xyz")
    assert r.status_code == 404
    body = r.json()
    assert body["error"]["code"] == "TOKEN_NOT_FOUND"
    assert "requestId" in body["error"]
