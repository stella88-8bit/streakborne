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


# the two views of the habits screen
class Habits(CallbackData, prefix="habits", sep="_"):
	action: Literal["list", "archive"]


# "Archive" only asks, "Drop" does it: a streak is not lost by one tap
class Archive(CallbackData, prefix="arch", sep="_"):
	habit_id: Id


class Drop(CallbackData, prefix="drop", sep="_"):
	habit_id: Id


# The day is inside the button, so yesterday's message cannot mark today.
class Done(CallbackData, prefix="done", sep="_"):
	habit_id: Id
	day: Day


class Undo(CallbackData, prefix="undo", sep="_"):
	habit_id: Id
	day: Day


# "owned" is how many the player had when the button was drawn, so one button buys only once
class Buy(CallbackData, prefix="buy", sep="_"):
	item_id: Id
	owned: Annotated[int, Field(ge=0)]


class Use(CallbackData, prefix="use", sep="_"):
	code: Literal["potion", "scroll"]


# the screens behind the buttons under "Hero"
class Open(CallbackData, prefix="open", sep="_"):
	page: Literal["inventory", "stats", "top", "reminder", "language"]


class Language(CallbackData, prefix="lang", sep="_"):
	code: Literal["en", "ru"]


class Remind(CallbackData, prefix="remind", sep="_"):
	at: Literal["09:00", "18:00", "21:00", "off"]


class About(CallbackData, prefix="about", sep="_"):
	section: Literal[
		"basics",
		"buttons",
		"habits",
		"rewards",
		"midnight",
		"classes",
		"shop",
		"achievements",
		"reminder",
		"commands",
	]


class Admin(CallbackData, prefix="adm", sep="_"):
	action: Literal["players", "help", "panel", "reset", "broadcast", "cancel"]


# Telegram IDs do not fit into a "serial", they are "bigint"
class Wipe(CallbackData, prefix="wipe", sep="_"):
	player_id: Annotated[int, Field(ge=1, le=2**63 - 1)]
