from datetime import UTC, datetime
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
from bot.services.parser import (
    ParseExpenseError,
    match_category_id,
    parse_expense,
)
from bot.states import ExpenseForm

router = Router()


def _format_saved(
    amount: str | Decimal, category_name: str, comment: str | None
) -> str:
    desc = f" ({comment})" if comment else ""
    return f"Записано: <b>{amount}</b> — {category_name}{desc}"


@router.message(F.text & ~F.text.startswith("/"))
async def handle_expense_text(
    message: Message, state: FSMContext, api: SpendlogClient
) -> None:
    await state.clear()
    text = message.text or ""

    try:
        parsed = parse_expense(text)
    except ParseExpenseError as exc:
        await message.answer(str(exc))
        return

    try:
        categories = await api.get_categories(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(
            "Чат не привязан. Получите код в настройках Spendlog "
            "и отправьте /link <code>КОД</code>."
        )
        return

    if not categories:
        await message.answer("У вас нет ни одной категории. Создайте их в веб-версии.")
        return

    matched_id = match_category_id(parsed.comment, categories)
    tx_date = (message.date or datetime.now(UTC)).astimezone(UTC)
    idempotency_key = f"tg:{message.chat.id}:{message.message_id}"

    if matched_id is not None:
        cat_name = next(c["name"] for c in categories if c["id"] == matched_id)
        tx = await api.create_transaction(
            chat_id=message.chat.id,
            idempotency_key=idempotency_key,
            category_id=matched_id,
            amount=parsed.amount,
            date=tx_date,
            comment=parsed.comment,
        )
        await message.answer(
            _format_saved(tx["amount"], cat_name, parsed.comment),
            reply_markup=undo_keyboard(),
        )
        return

    await state.set_state(ExpenseForm.waiting_for_category)
    await state.update_data(
        amount=str(parsed.amount),
        comment=parsed.comment,
        date=tx_date.isoformat(),
        idempotency_key=idempotency_key,
        categories={c["id"]: c["name"] for c in categories},
    )
    await message.answer(
        f"Сумма: <b>{parsed.amount}</b>. Выберите категорию:",
        reply_markup=categories_keyboard(categories),
    )


@router.callback_query(ExpenseForm.waiting_for_category, CategoryCallback.filter())
async def handle_category_chosen(
    callback: CallbackQuery,
    callback_data: CategoryCallback,
    state: FSMContext,
    api: SpendlogClient,
) -> None:
    data = await state.get_data()
    await state.clear()

    if not callback.message:
        await callback.answer()
        return

    cat_id = callback_data.category_id
    cats_map = data.get("categories", {})
    cat_name = cats_map.get(cat_id) or cats_map.get(str(cat_id), "Категория")

    tx = await api.create_transaction(
        chat_id=callback.message.chat.id,
        idempotency_key=data["idempotency_key"],
        category_id=cat_id,
        amount=Decimal(data["amount"]),
        date=datetime.fromisoformat(data["date"]),
        comment=data.get("comment"),
    )
    await callback.message.edit_text(
        _format_saved(tx["amount"], cat_name, data.get("comment")),
        reply_markup=undo_keyboard(),
    )
    await callback.answer()


@router.callback_query(ActionCallback.filter(F.name == "cancel"))
async def handle_cancel_selection(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if callback.message:
        await callback.message.edit_text("Отменено.")
    await callback.answer()
