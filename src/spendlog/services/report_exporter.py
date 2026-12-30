import asyncio
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from spendlog.core.settings import get_settings
from spendlog.core.uow import UnitOfWork
from spendlog.domain.enums import TransactionType
from spendlog.models import Transaction, User
from spendlog.schemas.report import ReportFilters

ExportFormat = Literal["csv", "xlsx", "pdf"]

MEDIA_TYPES: dict[ExportFormat, tuple[str, str]] = {
    "csv": ("text/csv; charset=utf-8", "csv"),
    "xlsx": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "xlsx",
    ),
    "pdf": ("application/pdf", "pdf"),
}


@dataclass(slots=True)
class ExportArtifact:
    content: bytes
    media_type: str
    filename: str


class ReportExportService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def export(
        self, user: User, filters: ReportFilters, fmt: ExportFormat
    ) -> ExportArtifact:
        settings = get_settings()
        transactions = await self._fetch_transactions(user.id, filters)
        payload = self._build_payload(transactions, filters, settings.default_timezone)
        raw_bytes = await self._run_binary(fmt, payload, settings.exporter_bin_path)

        media_type, ext = MEDIA_TYPES[fmt]
        stamp = datetime.now(settings.default_timezone).strftime("%Y-%m-%d")
        return ExportArtifact(
            content=raw_bytes,
            media_type=media_type,
            filename=f"spendlog-report-{stamp}.{ext}",
        )

    async def _fetch_transactions(
        self, user_id: int, filters: ReportFilters
    ) -> list[Transaction]:
        conditions = [Transaction.user_id == user_id]
        if filters.type is not None:
            conditions.append(Transaction.type == filters.type)
        if filters.date_from is not None:
            conditions.append(Transaction.date >= filters.date_from)
        if filters.date_to is not None:
            conditions.append(Transaction.date < filters.date_to + timedelta(days=1))

        stmt = (
            select(Transaction)
            .options(
                selectinload(Transaction.category),
                selectinload(Transaction.tags),
            )
            .where(*conditions)
            .order_by(Transaction.date.desc(), Transaction.id.desc())
        )
        return list((await self.uow.session.scalars(stmt)).all())

    def _build_payload(
        self, transactions: list[Transaction], filters: ReportFilters, tz
    ) -> dict:
        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")
        expense_by_cat: dict[str, Decimal] = {}
        tx_rows: list[dict] = []

        for tx in transactions:
            cat_name = tx.category.name if tx.category else "Без категории"
            if tx.type == TransactionType.INCOME:
                total_income += tx.amount
            else:
                total_expense += tx.amount
                expense_by_cat[cat_name] = (
                    expense_by_cat.get(cat_name, Decimal("0.00")) + tx.amount
                )

            local_dt = tx.date.astimezone(tz)
            tx_rows.append(
                {
                    "date": local_dt.strftime("%d.%m.%Y"),
                    "kind": tx.type.value,
                    "category": cat_name,
                    "description": tx.comment or "",
                    "amount": float(tx.amount),
                    "tags": [tag.name for tag in tx.tags],
                }
            )

        by_category = []
        for cat_name, amount in sorted(
            expense_by_cat.items(), key=lambda item: item[1], reverse=True
        ):
            share = (
                float((amount / total_expense) * Decimal("100"))
                if total_expense > 0
                else 0.0
            )
            by_category.append(
                {
                    "category": cat_name,
                    "amount": float(amount),
                    "share_percent": round(share, 1),
                }
            )

        now_local = datetime.now(tz)
        return {
            "title": "Отчёт о финансах Spendlog",
            "period": self._format_period(filters),
            "generated_at": now_local.strftime("%d.%m.%Y %H:%M"),
            "summary": {
                "total_income": float(total_income),
                "total_expense": float(total_expense),
                "balance": float(total_income - total_expense),
                "by_category": by_category,
            },
            "transactions": tx_rows,
        }

    @staticmethod
    def _format_period(filters: ReportFilters) -> str:
        start = (
            filters.date_from.strftime("%d.%m.%Y") if filters.date_from else "Начало"
        )
        end = filters.date_to.strftime("%d.%m.%Y") if filters.date_to else "Сегодня"
        return f"{start} — {end}"

    @staticmethod
    async def _run_binary(fmt: ExportFormat, payload: dict, bin_path: str) -> bytes:
        proc = await asyncio.create_subprocess_exec(
            bin_path,
            "--format",
            fmt,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        raw_input = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=raw_input), timeout=15.0
        )
        if proc.returncode != 0:
            err_msg = stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Exporter failed ({proc.returncode}): {err_msg}")
        return stdout
