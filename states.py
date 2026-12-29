"""Form steps. While a player is in a state, the bot is waiting for that answer."""

from aiogram.fsm.state import State, StatesGroup


class Register(StatesGroup):
	language = State()
	name = State()
	hero_class = State()


class NewHabit(StatesGroup):
	title = State()
	difficulty = State()
