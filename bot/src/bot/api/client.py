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
                "type": "expense",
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
