from datetime import datetime
from decimal import Decimal
from typing import Any

import httpx


class BotApiError(Exception):
    """Базовая ошибка API."""


class ChatNotLinkedError(BotApiError):
    """Чат не привязан к аккаунту (403)."""


class InvalidLinkCodeError(BotApiError):
    """Неверный или просроченный код (400/422)."""


class NothingToUndoError(BotApiError):
    """Нет операций для отмены или чат уже отвязан (404)."""


class SpendlogClient:
    def __init__(self, base_url: str, bot_secret: str) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={"X-Bot-Secret": bot_secret},
            timeout=10.0,
        )

    async def close(self) -> None:
        await self._client.aclose()

    def _raise_for_status(self, response: httpx.Response) -> None:
        if response.is_success:
            return
        if response.status_code == 403:
            raise ChatNotLinkedError()
        if response.status_code == 404:
            raise NothingToUndoError()
        if response.status_code in (400, 422):
            raise InvalidLinkCodeError()
        response.raise_for_status()

    async def link_chat(self, code: str, chat_id: int, username: str | None) -> None:
        res = await self._client.post(
            "/telegram/bot/link",
            json={"code": code, "chat_id": chat_id, "username": username},
        )
        self._raise_for_status(res)

    async def unlink_chat(self, chat_id: int) -> None:
        res = await self._client.delete(f"/telegram/bot/link/{chat_id}")
        self._raise_for_status(res)

    async def get_categories(self, chat_id: int) -> list[dict[str, Any]]:
        res = await self._client.get(
            "/telegram/bot/categories", params={"chat_id": chat_id}
        )
        self._raise_for_status(res)
        return res.json()

    async def create_transaction(
        self,
        chat_id: int,
        idempotency_key: str,
        category_id: int,
        amount: Decimal,
        date: datetime,
        comment: str | None,
        tx_type: str = "expense",
        tags: list[str] | None = None,
    ) -> dict[str, Any]:
        res = await self._client.post(
            "/telegram/bot/transactions",
            json={
                "chat_id": chat_id,
                "idempotency_key": idempotency_key,
                "category_id": category_id,
                "amount": str(amount),
                "date": date.isoformat(),
                "comment": comment,
                "type": tx_type,
                "tags": tags or [],
            },
        )
        self._raise_for_status(res)
        return res.json()

    async def undo_last_transaction(self, chat_id: int) -> dict[str, Any]:
        res = await self._client.delete(
            "/telegram/bot/transactions/last", params={"chat_id": chat_id}
        )
        self._raise_for_status(res)
        return res.json()

    async def get_pending_notifications(self) -> list[dict[str, Any]]:
        res = await self._client.get("/telegram/bot/notifications/pending")
        self._raise_for_status(res)
        return res.json()

    async def ack_notification(self, chat_id: int, kind: str, period_key: str) -> None:
        res = await self._client.post(
            "/telegram/bot/notifications/ack",
            json={
                "chat_id": chat_id,
                "kind": kind,
                "period_key": period_key,
            },
        )
        self._raise_for_status(res)

    async def get_pending_summaries(self, week_key: str) -> list[dict[str, Any]]:
        res = await self._client.get(
            "/telegram/bot/summaries/pending", params={"week_key": week_key}
        )
        self._raise_for_status(res)
        return res.json()

    async def ack_summary(self, chat_id: int, week_key: str) -> None:
        res = await self._client.post(
            "/telegram/bot/summaries/ack",
            json={"chat_id": chat_id, "week_key": week_key},
        )
        self._raise_for_status(res)

    async def get_categories_report(
        self,
        chat_id: int,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"chat_id": chat_id, "type": "expense"}
        if date_from:
            params["date_from"] = date_from
        if date_to:
            params["date_to"] = date_to
        res = await self._client.get("/telegram/bot/reports/categories", params=params)
        self._raise_for_status(res)
        return res.json()

    async def get_budgets_overview(
        self, chat_id: int, month: str | None = None
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"chat_id": chat_id}
        if month:
            params["month"] = month
        res = await self._client.get("/telegram/bot/budgets", params=params)
        self._raise_for_status(res)
        return res.json()

    async def get_goals(self, chat_id: int) -> list[dict[str, Any]]:
        res = await self._client.get("/telegram/bot/goals", params={"chat_id": chat_id})
        self._raise_for_status(res)
        return res.json()

    async def add_goal_contribution(
        self,
        chat_id: int,
        goal_id: int,
        amount: Decimal,
        date: datetime,
        comment: str | None = None,
    ) -> dict[str, Any]:
        res = await self._client.post(
            f"/telegram/bot/goals/{goal_id}/contributions",
            json={
                "chat_id": chat_id,
                "amount": str(amount),
                "date": date.isoformat(),
                "comment": comment,
            },
        )
        self._raise_for_status(res)
        return res.json()

    async def suggest_category(
        self,
        chat_id: int,
        comment: str,
        amount: Decimal | None = None,
        date: datetime | None = None,
        tx_type: str | None = None,
    ) -> dict | None:
        params: dict[str, str | int] = {"chat_id": chat_id, "comment": comment}
        if amount is not None:
            params["amount"] = str(amount)
        if date is not None:
            params["date"] = date.isoformat()
        if tx_type is not None:
            params["type"] = tx_type

        res = await self._client.get("/telegram/bot/categories/suggest", params=params)
        res.raise_for_status()
        return res.json()

    async def get_templates(self, chat_id: int) -> list[dict[str, Any]]:
        res = await self._client.get(
            "/telegram/bot/templates", params={"chat_id": chat_id}
        )
        self._raise_for_status(res)
        return res.json()

    async def get_digest(self, chat_id: int) -> dict[str, Any]:
        res = await self._client.get(
            "/telegram/bot/digest", params={"chat_id": chat_id}
        )
        self._raise_for_status(res)
        return res.json()

    async def get_settings(self, chat_id: int) -> dict[str, Any]:
        res = await self._client.get(
            "/telegram/bot/settings", params={"chat_id": chat_id}
        )
        self._raise_for_status(res)
        return res.json()

    async def get_recent_transactions(
        self, chat_id: int, limit: int = 5
    ) -> list[dict[str, Any]]:
        res = await self._client.get(
            "/telegram/bot/transactions",
            params={"chat_id": chat_id, "limit": limit},
        )
        self._raise_for_status(res)
        return res.json()

    async def create_template_from_transaction(
        self, chat_id: int, transaction_id: int, name: str | None = None
    ) -> dict[str, Any]:
        res = await self._client.post(
            "/telegram/bot/templates/from-transaction",
            json={
                "chat_id": chat_id,
                "transaction_id": transaction_id,
                "name": name,
            },
        )
        self._raise_for_status(res)
        return res.json()

    async def export_report(
        self,
        chat_id: int,
        fmt: str = "xlsx",
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> tuple[bytes, str]:
        params: dict[str, Any] = {"chat_id": chat_id, "fmt": fmt}
        if date_from:
            params["date_from"] = date_from
        if date_to:
            params["date_to"] = date_to

        res = await self._client.get(
            "/telegram/bot/export", params=params, timeout=20.0
        )
        self._raise_for_status(res)

        filename = f"spendlog-report.{fmt}"
        disp = res.headers.get("Content-Disposition", "")
        if 'filename="' in disp:
            filename = disp.split('filename="', 1)[1].split('"', 1)[0]
        return res.content, filename

    async def delete_transaction(self, chat_id: int, transaction_id: int) -> None:
        res = await self._client.delete(
            f"/telegram/bot/transactions/{transaction_id}",
            params={"chat_id": chat_id},
        )
        self._raise_for_status(res)

    async def search_transactions(
        self,
        chat_id: int,
        query: str,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"chat_id": chat_id, "q": query}
        if date_from is not None:
            params["date_from"] = date_from.isoformat()
        if date_to is not None:
            params["date_to"] = date_to.isoformat()
        res = await self._client.get("/telegram/bot/transactions/search", params=params)
        self._raise_for_status(res)
        return res.json()

    async def update_transaction_amount(
        self, chat_id: int, transaction_id: int, amount: Decimal
    ) -> dict[str, Any]:
        res = await self._client.patch(
            f"/telegram/bot/transactions/{transaction_id}",
            json={"chat_id": chat_id, "amount": str(amount)},
        )
        self._raise_for_status(res)
        return res.json()
