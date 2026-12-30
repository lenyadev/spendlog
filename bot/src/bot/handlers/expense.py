from datetime import UTC, datetime, timedelta
from decimal import Decimal

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.keyboards import (
    ActionCallback,
    CategoryCallback,
    categories_keyboard,
    undo_keyboard,
)
from bot.services.parser import ParseExpenseError, match_category_id, parse_transaction
from bot.states import ExpenseForm
from bot.texts import (
    ERR_NO_CATEGORIES,
    ERR_NOT_LINKED,
    ERR_SESSION_EXPIRED,
    MSG_CANCELLED,
    choose_category_prompt,
    tx_saved,
)

router = Router()


def _append_warning(text: str, tx: dict) -> str:
    warning = tx.get("budget_warning")
    if warning:
        return f"{text}\n⚠️ {warning}"
    return text


@router.message(F.text & ~F.text.startswith("/"))
async def handle_expense_text(
    message: Message, state: FSMContext, api: SpendlogClient
) -> None:
    await state.clear()
    text = message.text or ""

    try:
        parsed = parse_transaction(text)
    except ParseExpenseError as exc:
        await message.answer(str(exc))
        return

    try:
        categories = await api.get_categories(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    if not categories:
        await message.answer(ERR_NO_CATEGORIES)
        return

    tx_date = (message.date or datetime.now(UTC)).astimezone(UTC) + timedelta(
        days=parsed.days_offset
    )
    idempotency_key = f"tg:{message.chat.id}:{message.message_id}"

    matched_id = match_category_id(parsed.comment, categories)
    suggest_source: str | None = None

    if matched_id is None and parsed.comment:
        suggestion = await api.suggest_category(
            chat_id=message.chat.id,
            comment=parsed.comment,
            amount=parsed.amount,
            date=tx_date,
            tx_type=parsed.tx_type,
        )
        if suggestion is not None:
            matched_id = suggestion.get("category_id")
            suggest_source = suggestion.get("source")

    if matched_id is not None:
        cat_name = next(c["name"] for c in categories if c["id"] == matched_id)
        tx = await api.create_transaction(
            chat_id=message.chat.id,
            idempotency_key=idempotency_key,
            category_id=matched_id,
            amount=parsed.amount,
            date=tx_date,
            comment=parsed.comment,
            tx_type=parsed.tx_type,
            tags=parsed.tags,
        )
        reply = tx_saved(
            tx["amount"], parsed.tx_type, cat_name, parsed.comment, parsed.tags
        )
        if suggest_source == "ml":
            reply = f"{reply}\n<i>Подобрано автоматически</i>"
        await message.answer(_append_warning(reply, tx), reply_markup=undo_keyboard())
        return

    await state.set_state(ExpenseForm.waiting_for_category)
    await state.update_data(
        amount=str(parsed.amount),
        tx_type=parsed.tx_type,
        comment=parsed.comment,
        tags=parsed.tags,
        date=tx_date.isoformat(),
        idempotency_key=idempotency_key,
        categories={c["id"]: c["name"] for c in categories},
    )
    await message.answer(
        choose_category_prompt(parsed.amount, parsed.tx_type),
        reply_markup=categories_keyboard(categories),
    )


@router.callback_query(CategoryCallback.filter())
async def handle_category_chosen(
    callback: CallbackQuery,
    callback_data: CategoryCallback,
    state: FSMContext,
    api: SpendlogClient,
) -> None:
    data = await state.get_data()
    await state.clear()

    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    if not data or "amount" not in data:
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.answer(ERR_SESSION_EXPIRED, show_alert=True)
        return

    cat_id = callback_data.category_id
    cats_map = data.get("categories", {})
    cat_name = cats_map.get(cat_id) or cats_map.get(str(cat_id), "Категория")
    tx_type = data.get("tx_type", "expense")
    tags = data.get("tags", [])

    tx = await api.create_transaction(
        chat_id=callback.message.chat.id,
        idempotency_key=data["idempotency_key"],
        category_id=cat_id,
        amount=Decimal(data["amount"]),
        date=datetime.fromisoformat(data["date"]),
        comment=data.get("comment"),
        tx_type=tx_type,
        tags=tags,
    )
    reply = tx_saved(tx["amount"], tx_type, cat_name, data.get("comment"), tags)
    await callback.message.edit_text(
        _append_warning(reply, tx),
        reply_markup=undo_keyboard(),
    )
    await callback.answer()


@router.callback_query(ActionCallback.filter(F.name == "cancel"))
async def handle_cancel_selection(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if isinstance(callback.message, Message):
        await callback.message.edit_text(MSG_CANCELLED)
    await callback.answer()
