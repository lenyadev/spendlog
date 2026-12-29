from aiogram.fsm.state import State, StatesGroup


class ExpenseForm(StatesGroup):
    waiting_for_category = State()
