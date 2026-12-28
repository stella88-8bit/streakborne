# КВЕСТ 2 и 4. Состояния (Лекция 4, слайд 7)
from aiogram.fsm.state import State, StatesGroup


class Register(StatesGroup):
	name = State()


# TODO квест 4: NewHabit с состояниями title и difficulty
