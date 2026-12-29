"""/about: the whole game explained, one page per button.

Damage, rewards, limits, prices and times come from the code and the database, so those
pages cannot fall behind. Class bonuses and the streak bonus are written out here by hand.
The pages are open to everyone, with or without a hero.
"""

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

import game
from callbacks import About
from database.shop_repo import get_items
from handlers.common import COMMANDS
from handlers.helpers import redraw
from keyboards import GUIDE, about_kb
from services.achievements import ACHIEVEMENTS
from services.reminders import DEFAULT_REMIND_AT
from texts import CLASS_BONUSES, ITEM_EFFECTS

router = Router()

INTRO = """\
Streakborne turns your habits into a hunt.
Do a real deed, mark it here and your hero grows. Miss it and your hero bleeds.

Choose a page below."""

BUTTONS = """\
Buttons under the input field:

✅ Today - your habits for today. Tap one to mark it done. Undo takes it back.
📋 Habits - all your habits. Add a new one or archive an old one.
🧙 Hero - your level, XP, HP, coins and achievements, with buttons for your inventory, \
statistics, the top and the reminder.
🛒 Shop - buy potions, shields and scrolls.
❓ Guide - this guide.
Cancel - leaves a question you do not want to answer.

📍 marks the page or the choice you are on."""

REMINDER = f"""\
A new hero is called at {DEFAULT_REMIND_AT:%H:%M}, if something is still unfinished.
Hero, then Reminder - pick a time or turn it off
/remind 07:30 - any other time (one call a day)
/remind off - silence

The call has the same buttons as Today, so you can mark a deed right there."""


def habits_page():
	limits = game.BASE_LIMITS
	return f"""\
Start in 📋 Habits, then Add habit. Take a ready one or write your own (up to 50 characters) \
and pick how heavy it is.

You may carry {limits.active} habits and add {limits.new_per_day} a day. Both grow by one \
at levels {game.LEVELS_PER_SLOT}, {game.LEVELS_PER_SLOT * 2}, {game.LEVELS_PER_SLOT * 3} and so on.

Archive removes a habit from the list and asks first. Its current streak is lost, its history \
stays.
The buttons of an old Today list work until midnight only."""


def rewards_page():
	lines = [
		f"{name.title()}: +{rule.xp} XP, +{rule.coins} coins, -{rule.damage} HP if missed"
		for name, rule in game.RULES.items()
	]
	return "\n".join(
		[
			*lines,
			"",
			"Every full 7 days of a streak add 10% XP, up to 50%.",
			"The next level needs 100 x level XP. A new level restores all HP.",
			"",
			"Undo gives the reward back. It is closed if the mark brought a new level "
			"or you have already spent the coins.",
		]
	)


MIDNIGHT = f"""\
A day ends at midnight in Dushanbe (UTC+5). Then you get the dawn report.

Each missed habit costs HP and resets its streak. A shield takes one miss by itself.
A second fully empty day in a row costs no HP, but streaks still reset.
The first mark after two empty days gives +{game.RETURN_HP} HP.

At 0 HP you lose all XP and half your coins, keep your level and rise with {game.MAX_HP} HP."""

CLASSES = f"You choose a class once, when you awaken.\n\n{CLASS_BONUSES}"


def shop_page(items):
	lines = []
	for item in items:
		effect = ITEM_EFFECTS.get(item["code"], "")
		# only the first letter: capitalize() would turn "XP" into "xp"
		lines.append(f"{item['title']} - {item['price']} coins\n{effect[:1].upper()}{effect[1:]}")
	use = "Use a potion or a scroll from Hero, then Inventory, or with /inventory."
	return "\n\n".join(["Buy in 🛒 Shop.", *lines, use])


def achievements_page():
	lines = [f"- {achievement.title}" for achievement in ACHIEVEMENTS]
	return "\n".join(["Earned once and kept forever. Hero shows yours.", "", *lines])


def commands_page():
	lines = [f"/{command} - {description}" for command, description in COMMANDS.items()]
	return "\n".join([*lines, "", "/top shows your hero's name to other players."])


# the key is what a button carries, the value is (button label, page)
PAGES = {
	"basics": ("Basics", lambda: INTRO),
	"buttons": ("Buttons", lambda: BUTTONS),
	"habits": ("Habits", habits_page),
	"rewards": ("XP and coins", rewards_page),
	"midnight": ("Midnight and HP", lambda: MIDNIGHT),
	"classes": ("Classes", lambda: CLASSES),
	"shop": ("Shop", None),
	"achievements": ("Achievements", achievements_page),
	"reminder": ("Reminder", lambda: REMINDER),
	"commands": ("Commands", commands_page),
}

LABELS = {section: label for section, (label, _) in PAGES.items()}


# Stands above the forms, so the menu button is never read as a name or a title.
@router.message(Command("about"))
@router.message(F.text.in_(GUIDE))
async def show_about(message: Message):
	await message.answer(INTRO, reply_markup=about_kb(LABELS, "basics"))


@router.callback_query(About.filter())
async def show_page(callback: CallbackQuery, callback_data: About, pool):
	if callback_data.section == "shop":
		# prices live in the database
		async with pool.acquire() as conn:
			text = shop_page(await get_items(conn))
	else:
		text = PAGES[callback_data.section][1]()
	await redraw(callback, about_kb(LABELS, callback_data.section), text)
	await callback.answer()
