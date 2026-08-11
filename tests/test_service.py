import pytest
from httpx import ASGITransport, AsyncClient

from service.database import Base, engine
from service.main import app


@pytest.fixture(autouse=True)
async def prepare_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_shorten_and_redirect_flow():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Shorten URL
        res = await ac.post(
            "/api/v1/shorten",
            json={"url": "https://www.schwab.com/automated-investing", "ttl_days": 30},
        )
        assert res.status_code == 201
        data = res.json()
        short_code = data["short_code"]
        assert len(short_code) > 0

        # 2. Test Redirection
        redirect_res = await ac.get(f"/{short_code}", follow_redirects=False)
        assert redirect_res.status_code == 307
        assert redirect_res.headers["location"] == "https://www.schwab.com/automated-investing"

        # 3. Query Analytics
        analytics_res = await ac.get(f"/api/v1/analytics/{short_code}")
        assert analytics_res.status_code == 200
        an_data = analytics_res.json()
        assert an_data["total_clicks"] == 1


@pytest.mark.asyncio
async def test_custom_alias_collision_returns_409():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        res1 = await ac.post(
            "/api/v1/shorten",
            json={"url": "https://example.com", "custom_alias": "my-alias"},
        )
        assert res1.status_code == 201

        # Attempting to register identical custom alias returns 409 Conflict
        res2 = await ac.post(
            "/api/v1/shorten",
            json={"url": "https://different-example.com", "custom_alias": "my-alias"},
        )
        assert res2.status_code == 409
        assert "already in use" in res2.json()["detail"]


@pytest.mark.asyncio
async def test_reserved_alias_returns_400():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Attempting to claim system route "healthz" returns 400 Bad Request
        res = await ac.post(
            "/api/v1/shorten",
            json={"url": "https://example.com", "custom_alias": "healthz"},
        )
        assert res.status_code == 400
        assert "reserved system keyword" in res.json()["detail"]


@pytest.mark.asyncio
async def test_auto_generated_short_code():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.post(
            "/api/v1/shorten",
            json={"url": "https://www.python.org"},
        )
        assert res.status_code == 201
        data = res.json()
        assert "short_code" in data
        assert len(data["short_code"]) > 0