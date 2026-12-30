from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.texts import ERR_NOT_LINKED, MSG_NO_BUDGETS, budget_overview

router = Router()


@router.message(Command("budget"))
async def cmd_budget(message: Message, api: SpendlogClient) -> None:
    try:
        overview = await api.get_budgets_overview(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    if (
        not overview.get("overall")
        and not overview.get("categories")
        and not overview.get("flexible")
    ):
        await message.answer(MSG_NO_BUDGETS)
        return

    await message.answer(budget_overview(overview))
