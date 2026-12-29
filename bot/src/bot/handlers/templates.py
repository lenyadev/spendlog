from datetime import UTC, datetime
from decimal import Decimal

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.keyboards import TemplateCallback, templates_keyboard, undo_keyboard
from bot.texts import ERR_NOT_LINKED, tx_saved

router = Router()


@router.message(Command("templates"))
async def cmd_templates(message: Message, api: SpendlogClient) -> None:
    try:
        templates = await api.get_templates(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    ready = [t for t in templates if t.get("amount") is not None]
    if not ready:
        await message.answer(
            "Нет шаблонов с указанной суммой. Создайте их в настройках Spendlog."
        )
        return

    await message.answer(
        "⚡ <b>Быстрые шаблоны</b>\nНажмите, чтобы записать операцию:",
        reply_markup=templates_keyboard(ready),
    )


@router.callback_query(TemplateCallback.filter())
async def cb_apply_template(
    callback: CallbackQuery,
    callback_data: TemplateCallback,
    api: SpendlogClient,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    chat_id = callback.message.chat.id
    templates = await api.get_templates(chat_id)
    tpl = next((t for t in templates if t["id"] == callback_data.template_id), None)
    if tpl is None or tpl.get("amount") is None:
        await callback.answer("Шаблон не найден.", show_alert=True)
        return

    categories = await api.get_categories(chat_id)
    cat_name = next(
        (c["name"] for c in categories if c["id"] == tpl["category_id"]),
        "Категория",
    )
    tag_names = [tag["name"] for tag in tpl.get("tags", [])]

    tx = await api.create_transaction(
        chat_id=chat_id,
        idempotency_key=f"tg_tpl:{chat_id}:{callback.id}",
        category_id=tpl["category_id"],
        amount=Decimal(str(tpl["amount"])),
        date=datetime.now(UTC),
        comment=tpl.get("comment") or tpl["name"],
        tx_type=tpl["type"],
        tags=tag_names,
    )
    text = tx_saved(
        tx["amount"],
        tpl["type"],
        cat_name,
        tpl.get("comment") or tpl["name"],
        tag_names,
    )
    if tx.get("budget_warning"):
        text += f"\n⚠️ {tx['budget_warning']}"

    await callback.message.edit_text(text, reply_markup=undo_keyboard())
    await callback.answer()
