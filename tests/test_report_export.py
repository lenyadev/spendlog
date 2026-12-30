from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from spendlog.services.report_exporter import ReportExportService


@pytest.mark.asyncio
async def test_export_endpoint_returns_attachment(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    fake_bytes = b"%PDF-1.4 fake content"
    with patch.object(
        ReportExportService,
        "_run_binary",
        new=AsyncMock(return_value=fake_bytes),
    ) as mock_run:
        res = await client.get(
            "/reports/export",
            params={
                "format": "pdf",
                "date_from": "2026-12-01",
                "date_to": "2026-12-30",
            },
            headers=auth_headers,
        )

    assert res.status_code == 200
    assert res.content == fake_bytes
    assert res.headers["content-type"] == "application/pdf"
    assert (
        'attachment; filename="spendlog-report-' in res.headers["content-disposition"]
    )
    assert res.headers["content-disposition"].endswith('.pdf"')
    mock_run.assert_awaited_once()


@pytest.mark.asyncio
async def test_export_endpoint_validates_format_and_dates(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    bad_fmt = await client.get(
        "/reports/export",
        params={"format": "docx"},
        headers=auth_headers,
    )
    assert bad_fmt.status_code == 422

    bad_dates = await client.get(
        "/reports/export",
        params={"date_from": "2026-12-30", "date_to": "2026-12-01"},
        headers=auth_headers,
    )
    assert bad_dates.status_code == 422


@pytest.mark.asyncio
async def test_export_builds_expected_payload_from_transactions(
    client: AsyncClient,
    auth_headers: dict[str, str],
    create_category,
    create_tag,
    create_transaction,
) -> None:
    cat = await create_category(name="Продукты", group="needs", headers=auth_headers)
    tag = await create_tag(name="еда", headers=auth_headers)
    await create_transaction(
        category_id=cat["id"],
        type="expense",
        amount="1250.50",
        date="2026-12-15T12:00:00Z",
        comment="Супермаркет",
        tag_ids=[tag["id"]],
        headers=auth_headers,
    )

    with patch.object(
        ReportExportService,
        "_run_binary",
        new=AsyncMock(return_value=b"ok"),
    ) as mock_run:
        res = await client.get(
            "/reports/export",
            params={"format": "csv"},
            headers=auth_headers,
        )

    assert res.status_code == 200
    fmt_arg, payload_arg, _ = mock_run.await_args.args
    assert fmt_arg == "csv"
    assert payload_arg["summary"]["total_expense"] == 1250.5
    assert payload_arg["summary"]["by_category"][0]["share_percent"] == 100.0
    assert payload_arg["transactions"][0]["tags"] == ["еда"]
