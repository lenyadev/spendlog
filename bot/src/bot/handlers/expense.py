import asyncio
from datetime import UTC, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.api.client import (
    ChatNotLinkedError,
    InvalidLinkCodeError,
    NothingToUndoError,
    SpendlogClient,
)
from bot.keyboards import (
    ActionCallback,
    CategoryCallback,
    SaveTemplateCallback,
    categories_keyboard,
    undo_keyboard,
)
from bot.services.parser import (
    ParseExpenseError,
    match_category_id,
    parse_amount_reply,
    parse_transaction,
)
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

# Кэш соответствия (chat_id, bot_message_id) -> transaction_id для правки суммы реплаем
_BOT_MSG_TX: dict[tuple[int, int], int] = {}
_MAX_TRACKED_MSGS = 2000


def _track_bot_message(chat_id: int, message_id: int, tx_id: int) -> None:
    if len(_BOT_MSG_TX) >= _MAX_TRACKED_MSGS:
        oldest_key = next(iter(_BOT_MSG_TX))
        _BOT_MSG_TX.pop(oldest_key, None)
    _BOT_MSG_TX[(chat_id, message_id)] = tx_id


def _extract_tx_id_from_reply(reply_msg: Message) -> int | None:
    tx_id = _BOT_MSG_TX.get((reply_msg.chat.id, reply_msg.message_id))
    if tx_id is not None:
        return tx_id

    # Fallback: если в callback_data кнопки зашит id вида "...:123"
    if reply_msg.reply_markup:
        for row in reply_msg.reply_markup.inline_keyboard:
            for btn in row:
                if btn.callback_data and ":" in btn.callback_data:
                    tail = btn.callback_data.rsplit(":", 1)[-1]
                    if tail.isdigit():
                        return int(tail)
    return None


def _resolve_tx_datetime(
    message: Message, parsed_date, tz_name: str = "Europe/Moscow"
) -> datetime:
    tz = ZoneInfo(tz_name)
    now_local = (message.date or datetime.now(UTC)).astimezone(tz)
    if parsed_date is None:
        return now_local.astimezone(UTC)

    combined = now_local.replace(
        year=parsed_date.year,
        month=parsed_date.month,
        day=parsed_date.day,
    )
    # Если при подстановке сегодняшней даты время
    # оказалось чуть в будущем (напр. 28.12 сегодня),
    # не вылезаем за фактическое now_local
    if combined > now_local:
        combined = now_local
    return combined.astimezone(UTC)


def _append_warning(text: str, tx: dict) -> str:
    warning = tx.get("budget_warning")
    if warning:
        return f"{text}\n⚠️ {warning}"
    return text


@router.message(F.reply_to_message & F.text & ~F.text.startswith("/"))
async def handle_reply_amount_edit(
    message: Message, state: FSMContext, api: SpendlogClient
) -> None:
    reply_to = message.reply_to_message
    if (
        reply_to is None
        or reply_to.from_user is None
        or message.bot is None
        or reply_to.from_user.id != message.bot.id
    ):
        # Реплай не на сообщение бота — обрабатываем как обычную новую операцию
        await handle_expense_text(message, state, api)
        return

    tx_id = _extract_tx_id_from_reply(reply_to)
    if tx_id is None:
        await message.answer("Не удалось определить операцию для исправления.")
        return

    try:
        new_amount = parse_amount_reply(message.text or "")
    except ParseExpenseError as exc:
        await message.answer(str(exc))
        return

    try:
        tx, categories = await asyncio.gather(
            api.update_transaction_amount(
                chat_id=message.chat.id,
                transaction_id=tx_id,
                amount=new_amount,
            ),
            api.get_categories(message.chat.id),
        )
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    cat_name = next(
        (c["name"] for c in categories if c["id"] == tx["category_id"]),
        "Категория",
    )
    tags = [t["name"] if isinstance(t, dict) else t for t in tx.get("tags", [])]
    reply = tx_saved(
        tx["amount"],
        tx.get("type", "expense"),
        cat_name,
        tx.get("comment"),
        tags,
    )
    sent = await message.answer(
        _append_warning(f"✏️ Сумма обновлена\n{reply}", tx),
        reply_markup=undo_keyboard(tx_id),
    )
    _track_bot_message(message.chat.id, sent.message_id, tx_id)


@router.message(F.text & ~F.text.startswith("/"))
async def handle_expense_text(
    message: Message, state: FSMContext, api: SpendlogClient
) -> None:
    await state.clear()
    text = message.text or ""

    try:
        categories, user_settings = await asyncio.gather(
            api.get_categories(message.chat.id),
            api.get_settings(message.chat.id),
        )
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    user_tz = (user_settings or {}).get("timezone") or "Europe/Moscow"
    local_today = (
        (message.date or datetime.now(UTC)).astimezone(ZoneInfo(user_tz)).date()
    )

    try:
        parsed = parse_transaction(text, today=local_today)
    except ParseExpenseError as exc:
        await message.answer(str(exc))
        return

    if not categories:
        await message.answer(ERR_NO_CATEGORIES)
        return

    tx_date = _resolve_tx_datetime(message, parsed.tx_date, tz_name=user_tz)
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
        sent = await message.answer(
            _append_warning(reply, tx), reply_markup=undo_keyboard(tx["id"])
        )
        _track_bot_message(message.chat.id, sent.message_id, tx["id"])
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


@router.callback_query(SaveTemplateCallback.filter())
async def handle_save_as_template(
    callback: CallbackQuery,
    callback_data: SaveTemplateCallback,
    api: SpendlogClient,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    try:
        tpl = await api.create_template_from_transaction(
            chat_id=callback.message.chat.id,
            transaction_id=callback_data.tx_id,
        )
    except ChatNotLinkedError:
        await callback.answer(ERR_NOT_LINKED, show_alert=True)
        return
    except InvalidLinkCodeError:
        await callback.answer("Такой шаблон уже существует.", show_alert=True)
        return
    except NothingToUndoError:
        await callback.answer("Операция не найдена.", show_alert=True)
        return

    await callback.message.edit_reply_markup(reply_markup=undo_keyboard())
    await callback.answer(f"📌 Шаблон «{tpl['name']}» сохранён!")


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
        reply_markup=undo_keyboard(tx["id"]),
    )
    _track_bot_message(callback.message.chat.id, callback.message.message_id, tx["id"])
    await callback.answer()


@router.callback_query(ActionCallback.filter(F.name == "cancel"))
async def handle_cancel_selection(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if isinstance(callback.message, Message):
        await callback.message.edit_text(MSG_CANCELLED)
    await callback.answer()
