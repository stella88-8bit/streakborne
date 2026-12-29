"""All keyboards. The data inside the inline buttons is described in callbacks.py."""

from aiogram.types import (
	InlineKeyboardButton,
	InlineKeyboardMarkup,
	KeyboardButton,
	ReplyKeyboardMarkup,
)

from callbacks import (
	ADD_HABIT,
	WRITE_OWN,
	Archive,
	Buy,
	ChooseClass,
	ChooseDifficulty,
	Done,
	ReadyHabit,
	Undo,
	Use,
)
from game import HERO_CLASSES, RULES


def reply_kb(*rows):
	"""Buttons under the input field. They simply send their own text."""
	return ReplyKeyboardMarkup(
		keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
		resize_keyboard=True,
	)


def inline_kb(rows):
	"""Buttons under a message. A row is a list of (text, data) pairs."""
	return InlineKeyboardMarkup(
		inline_keyboard=[
			[
				InlineKeyboardButton(
					text=text, callback_data=data if isinstance(data, str) else data.pack()
				)
				for text, data in row
			]
			for row in rows
		]
	)


def cancel_kb():
	return reply_kb(["Cancel"])


def main_kb():
	return reply_kb(["Today", "My habits"], ["Hero", "Shop"])


def class_kb():
	return inline_kb([[(name, ChooseClass(hero_class=name.lower())) for name in HERO_CLASSES]])


def ready_kb():
	return inline_kb(
		[
			[("Read 10 pages", ReadyHabit(code="read"))],
			[("Walk 20 minutes", ReadyHabit(code="walk"))],
			[("Drink water", ReadyHabit(code="water"))],
			[("Write my own", WRITE_OWN)],
		]
	)


def difficulty_kb():
	return inline_kb([[(name.title(), ChooseDifficulty(difficulty=name)) for name in RULES]])


def habits_kb(habits):
	rows = [[(f"Archive: {habit['title']}", Archive(habit_id=habit["id"]))] for habit in habits]
	return inline_kb([*rows, [("Add habit", ADD_HABIT)]])


def done_kb(habit_id, day):
	return inline_kb([[("Mark it", Done(habit_id=habit_id, day=day))]])


def today_kb(habits, day):
	rows = []
	for habit in habits:
		done = Done(habit_id=habit["id"], day=day)
		if habit["done"]:
			undo = Undo(habit_id=habit["id"], day=day)
			rows.append([(f"✅ {habit['title']}", done), ("Undo", undo)])
		else:
			rows.append([(habit["title"], done)])
	return inline_kb(rows)


def shop_kb(items):
	return inline_kb(
		[[(f"{item['title']} - {item['price']} coins", Buy(item_id=item["id"]))] for item in items]
	)


def inventory_kb(items):
	# a shield is spent by itself, so it has no button
	return inline_kb(
		[
			[(f"Use {item['title']}", Use(code=item["code"]))]
			for item in items
			if item["code"] in ("potion", "scroll")
		]
	)
