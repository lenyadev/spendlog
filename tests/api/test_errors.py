import logging
import uuid

import httpx
import pytest
from fastapi import APIRouter

from spendlog.main import app


@pytest.fixture
def boom_route():

    router = APIRouter()
    count = len(app.router.routes)

    @router.get("/boom")
    async def boom_endpoint():
        raise RuntimeError("boom")

    app.include_router(router)

    yield
    del app.router.routes[count:]


async def test_error_handling(boom_route, caplog: pytest.LogCaptureFixture):
    caplog.set_level(logging.DEBUG, logger="spendlog")
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        response = await c.get("/boom")
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "boom" not in response.text

    record = next(r for r in caplog.records if getattr(r, "path", None) == "/boom")
    assert record.status_code == 500  # type: ignore[attr-defined]
    uuid.UUID(record.request_id)  # type: ignore[attr-defined]
    assert record.levelname == "ERROR"
