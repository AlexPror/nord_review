import pytest


@pytest.mark.asyncio
async def test_yadisk_oauth_status_disconnected(client):
    r = await client.get("/api/yadisk/oauth/status")
    assert r.status_code == 200
    data = r.json()
    assert data["connected"] is False
    assert "configured" in data


@pytest.mark.asyncio
async def test_yadisk_oauth_url_without_secret(client):
    r = await client.get("/api/yadisk/oauth/url")
    assert r.status_code in (503, 200)
