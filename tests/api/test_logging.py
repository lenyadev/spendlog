import logging

import pytest


async def test_health(client, caplog: pytest.LogCaptureFixture):
    caplog.set_level(logging.DEBUG, logger="spendlog")
    await client.get("/health")

    record = next(r for r in caplog.records if getattr(r, "path", None) == "/health")
    assert record.status_code == 200  # type: ignore[attr-defined]
    assert record.levelname == "DEBUG"


async def test_404_page(client, caplog: pytest.LogCaptureFixture):
    caplog.set_level(logging.DEBUG, logger="spendlog")
    await client.get("/no-such-route")

    record = next(
        r for r in caplog.records if getattr(r, "path", None) == "/no-such-route"
    )
    assert record.status_code == 404  # type: ignore[attr-defined]
    assert record.levelname == "INFO"
