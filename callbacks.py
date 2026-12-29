"""What is written inside the inline buttons.

Each class describes one kind of button. aiogram packs it into a short string and checks
the types when the string comes back: Done(habit_id=7, day=...) <-> "done_7_2026-12-28".
A string that does not fit is ignored and ends up in handlers/other.py.
"""

from datetime import date
from typing import Annotated, Literal

from aiogram.filters.callback_data import CallbackData
from pydantic import Field, PlainSerializer

# the range of a Postgres "serial"
Id = Annotated[int, Field(ge=1, le=2**31 - 1)]
# aiogram cannot pack a date by itself
Day = Annotated[date, PlainSerializer(date.isoformat, return_type=str)]

# buttons without any data
ADD_HABIT = "add_habit"
WRITE_OWN = "ready_own"


class ChooseClass(CallbackData, prefix="class", sep="_"):
	hero_class: Literal["warrior", "mage", "rogue"]


class ReadyHabit(CallbackData, prefix="ready", sep="_"):
	code: Literal["read", "walk", "water"]


class ChooseDifficulty(CallbackData, prefix="diff", sep="_"):
	difficulty: Literal["easy", "medium", "hard"]


class Archive(CallbackData, prefix="arch", sep="_"):
	habit_id: Id


# The day is inside the button, so yesterday's message cannot mark today.
class Done(CallbackData, prefix="done", sep="_"):
	habit_id: Id
	day: Day


class Undo(CallbackData, prefix="undo", sep="_"):
	habit_id: Id
	day: Day


class Buy(CallbackData, prefix="buy", sep="_"):
	item_id: Id


class Use(CallbackData, prefix="use", sep="_"):
	code: Literal["potion", "scroll"]
