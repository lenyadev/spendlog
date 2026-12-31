from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.keyboards import ExportFormatCallback, export_format_keyboard
from bot.texts import ERR_NOT_LINKED

router = Router()


async def _send_export_file(target_msg: Message, api: SpendlogClient, fmt: str) -> None:
    try:
        settings = await api.get_settings(target_msg.chat.id)
    except ChatNotLinkedError:
        await target_msg.answer(ERR_NOT_LINKED)
        return

    tz_name = settings.get("timezone") or "Europe/Moscow"
    today_local = datetime.now(ZoneInfo(tz_name)).date()
    date_from = today_local.replace(day=1).isoformat()
    date_to = today_local.isoformat()

    content, filename = await api.export_report(
        chat_id=target_msg.chat.id,
        fmt=fmt,
        date_from=date_from,
        date_to=date_to,
    )
    doc = BufferedInputFile(content, filename=filename)
    await target_msg.answer_document(
        doc,
        caption=f"📎 Отчёт за {today_local.strftime('%m.%Y')} ({fmt.upper()})",
    )


@router.message(Command("export"))
async def cmd_export(
    message: Message, command: CommandObject, api: SpendlogClient
) -> None:
    arg = (command.args or "").strip().lower()
    if arg in ("xlsx", "pdf"):
        await _send_export_file(message, api, arg)
        return

    if arg:
        await message.answer(
            "Поддерживаемые форматы: <code>xlsx</code> или <code>pdf</code>.\n"
            "Например: <code>/export xlsx</code>"
        )
        return

    await message.answer(
        "Выберите формат файла для выгрузки отчёта за текущий месяц:",
        reply_markup=export_format_keyboard(),
    )


@router.callback_query(ExportFormatCallback.filter())
async def handle_export_callback(
    callback: CallbackQuery,
    callback_data: ExportFormatCallback,
    api: SpendlogClient,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    await callback.answer("Формирую файл…")
    await callback.message.edit_reply_markup(reply_markup=None)
    await _send_export_file(callback.message, api, callback_data.fmt)
