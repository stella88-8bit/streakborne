"""All keyboards. The data inside the inline buttons is described in callbacks.py.

A button under the input field sends its own text, so handlers compare it with these names.
A chat keeps the keyboard it was last given, therefore the old name of a button stays too.
"""

from aiogram.types import (
	InlineKeyboardButton,
	InlineKeyboardMarkup,
	KeyboardButton,
	ReplyKeyboardMarkup,
)

from callbacks import (
	ADD_HABIT,
	WRITE_OWN,
	About,
	Admin,
	Archive,
	Buy,
	ChooseClass,
	ChooseDifficulty,
	Done,
	Drop,
	Habits,
	Language,
	Open,
	ReadyHabit,
	Remind,
	Undo,
	Use,
)
from game import HERO_CLASSES, RULES
from i18n import LANGUAGES, N_, tr, variants

# every name a button may come back with; the first one is the English name shown today
TODAY = (*variants(N_("✅ Today")), "Today")
HABITS = (*variants(N_("📋 Habits")), "My habits")
HERO = (*variants(N_("🧙 Hero")), "Hero")
SHOP = (*variants(N_("🛒 Shop")), "Shop")
GUIDE = (*variants(N_("❓ Guide")), "About")
CANCEL = variants(N_("Cancel"))

# marks the button of what is on screen now
HERE = "📍 "
# a shield is spent by itself, so it has no "use" button
USABLE = ("potion", "scroll")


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
	return reply_kb([tr(CANCEL[0])])


def main_kb(admin=False):
	# the everyday action gets a whole row, the places to visit come in pairs
	today, habits, hero, shop, guide = (
		tr(names[0]) for names in (TODAY, HABITS, HERO, SHOP, GUIDE)
	)
	rows = [[today], [habits, hero], [shop, guide]]
	if admin:
		rows.append(["Admin", "Reset me"])
	return reply_kb(*rows)


def class_kb():
	return inline_kb([[(tr(name), ChooseClass(hero_class=name.lower())) for name in HERO_CLASSES]])


def language_kb(current=None):
	return inline_kb(
		[[(marked(name, code == current), Language(code=code)) for code, name in LANGUAGES.items()]]
	)


def ready_kb():
	return inline_kb(
		[
			[(tr("Read 10 pages"), ReadyHabit(code="read"))],
			[(tr("Walk 20 minutes"), ReadyHabit(code="walk"))],
			[(tr("Drink water"), ReadyHabit(code="water"))],
			[(tr("Write my own"), WRITE_OWN)],
		]
	)


# the names come from game.RULES, this list makes them translatable
DIFFICULTIES = {"easy": N_("Easy"), "medium": N_("Medium"), "hard": N_("Hard")}


def difficulty_kb():
	label = N_("{difficulty}: +{xp} XP, -{damage} HP if missed")
	return inline_kb(
		[
			[
				(
					tr(label, difficulty=tr(DIFFICULTIES[name]), xp=rule.xp, damage=rule.damage),
					ChooseDifficulty(difficulty=name),
				)
			]
			for name, rule in RULES.items()
		]
	)


def add_row():
	return [(tr("➕ Add habit"), ADD_HABIT)]


def add_habit_kb():
	return inline_kb([add_row()])


def habits_kb(habits):
	rows = [add_row()]
	if habits:
		rows.append([(tr("🗄 Archive…"), Habits(action="archive"))])
	return inline_kb(rows)


def release_kb(habits):
	"""Pick the habit to archive."""
	rows = [[(habit["title"], Archive(habit_id=habit["id"]))] for habit in habits]
	return inline_kb([*rows, [(tr("⬅️ Back"), Habits(action="list"))]])


def drop_kb(habit_id):
	back = (tr("⬅️ Back"), Habits(action="archive"))
	return inline_kb([[(tr("Yes, archive"), Drop(habit_id=habit_id)), back]])


def done_kb(habit_id, day):
	return inline_kb([[(tr("Mark it"), Done(habit_id=habit_id, day=day))]])


def today_kb(habits, day):
	rows = []
	for habit in habits:
		done = Done(habit_id=habit["id"], day=day)
		if habit["done"]:
			undo = Undo(habit_id=habit["id"], day=day)
			rows.append([(f"✅ {habit['title']}", done), (tr("Undo"), undo)])
		else:
			rows.append([(habit["title"], done)])
	return inline_kb(rows)


def shop_kb(items):
	"""items come from get_shelf: each one says how many the player has."""
	label = N_("{item} - {price} coins")
	return inline_kb(
		[
			[
				(
					tr(label, item=tr(item["title"]), price=item["price"]),
					Buy(item_id=item["id"], owned=item["owned"]),
				)
			]
			for item in items
		]
	)


def inventory_kb(items):
	return inline_kb(
		[
			[(tr("Use {item}", item=tr(item["title"])), Use(code=item["code"]))]
			for item in items
			if item["code"] in USABLE
		]
	)


def bought_kb(code):
	rows = [[(tr("Use now"), Use(code=code))]] if code in USABLE else []
	return inline_kb([*rows, [(tr("🎒 Inventory"), Open(page="inventory"))]])


def hero_kb():
	return inline_kb(
		[
			[
				(tr("🎒 Inventory"), Open(page="inventory")),
				(tr("📊 Stats"), Open(page="stats")),
			],
			[(tr("🏆 Top"), Open(page="top")), (tr("⏰ Reminder"), Open(page="reminder"))],
			[(tr("🌐 Language"), Open(page="language"))],
		]
	)


def marked(label, is_current):
	return HERE + label if is_current else label


def reminder_kb(current):
	"""current is "HH:MM" or "off"."""
	times = [(marked(at, at == current), Remind(at=at)) for at in ("09:00", "18:00", "21:00")]
	off = (marked(tr("🔕 Off"), current == "off"), Remind(at="off"))
	return inline_kb([times, [off]])


def about_kb(labels, current):
	"""Two page buttons in a row. "labels" maps a section to the text on its button."""
	buttons = [
		(marked(tr(label), section == current), About(section=section))
		for section, label in labels.items()
	]
	return inline_kb([buttons[i : i + 2] for i in range(0, len(buttons), 2)])


def admin_kb(current):
	def page(label, action):
		return marked(label, action == current), Admin(action=action)

	return inline_kb(
		[
			[page("Players", "players"), page("Commands", "help")],
			[page("Summary", "panel"), ("Reset my data", Admin(action="reset"))],
		]
	)


def confirm_kb(yes_text, yes):
	"""Ask before something that cannot be taken back. "yes" is the data of that button."""
	return inline_kb([[(yes_text, yes), ("No", Admin(action="cancel"))]])
