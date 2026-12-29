from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.api.client import ChatNotLinkedError, SpendlogClient
from bot.keyboards import GoalContributeCallback, goals_keyboard
from bot.states import GoalForm
from bot.texts import (
    ERR_GOAL_SESSION_EXPIRED,
    ERR_INVALID_GOAL_AMOUNT,
    ERR_NOT_LINKED,
    ERR_PARSE_NON_POSITIVE,
    MSG_GOAL_AMOUNT_PROMPT,
    MSG_NO_GOALS,
    goal_contributed,
    goals_list,
)

router = Router()


@router.message(Command("goals"))
async def cmd_goals(message: Message, state: FSMContext, api: SpendlogClient) -> None:
    await state.clear()
    try:
        goals = await api.get_goals(message.chat.id)
    except ChatNotLinkedError:
        await message.answer(ERR_NOT_LINKED)
        return

    if not goals:
        await message.answer(MSG_NO_GOALS)
        return

    kb = goals_keyboard(goals)
    await message.answer(
        goals_list(goals),
        reply_markup=kb if kb.inline_keyboard else None,
    )


@router.callback_query(GoalContributeCallback.filter())
async def cb_goal_contribute_start(
    callback: CallbackQuery,
    callback_data: GoalContributeCallback,
    state: FSMContext,
) -> None:
    if not isinstance(callback.message, Message):
        await callback.answer()
        return

    await state.set_state(GoalForm.waiting_for_amount)
    await state.update_data(goal_id=callback_data.goal_id)
    await callback.message.answer(MSG_GOAL_AMOUNT_PROMPT)
    await callback.answer()


@router.message(GoalForm.waiting_for_amount, F.text & ~F.text.startswith("/"))
async def handle_goal_amount(
    message: Message, state: FSMContext, api: SpendlogClient
) -> None:
    raw = (message.text or "").strip().replace(",", ".")
    try:
        amount = Decimal(raw)
    except InvalidOperation:
        await message.answer(ERR_INVALID_GOAL_AMOUNT)
        return

    if amount <= 0:
        await message.answer(ERR_PARSE_NON_POSITIVE)
        return

    data = await state.get_data()
    await state.clear()

    goal_id = data.get("goal_id")
    if not goal_id:
        await message.answer(ERR_GOAL_SESSION_EXPIRED)
        return

    await api.add_goal_contribution(
        chat_id=message.chat.id,
        goal_id=int(goal_id),
        amount=amount,
        date=datetime.now(UTC),
    )
    await message.answer(goal_contributed(amount))
