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
from handlers.helpers import redraw
from i18n import N_, tr
from keyboards import GUIDE, about_kb
from services.achievements import ACHIEVEMENTS
from services.reminders import DEFAULT_REMIND_AT
from texts import CLASS_BONUSES, COMMANDS, item_effect

router = Router()

INTRO = N_(
	"Streakborne turns your habits into a hunt.\n"
	"Do a real deed, mark it here and your hero grows. Miss it and your hero bleeds.\n\n"
	"Choose a page below."
)

BUTTONS = N_(
	"Buttons under the input field:\n\n"
	"✅ Today - your habits for today. Tap one to mark it done. Undo takes it back.\n"
	"📋 Habits - all your habits. Add a new one or archive an old one.\n"
	"🧙 Hero - your level, XP, HP, coins and achievements, with buttons for your inventory, "
	"statistics, the top, the reminder and the language.\n"
	"🛒 Shop - buy potions, shields and scrolls.\n"
	"❓ Guide - this guide.\n"
	"Cancel - leaves a question you do not want to answer.\n\n"
	"📍 marks the page or the choice you are on."
)


def intro_page():
	return tr(INTRO)


def buttons_page():
	return tr(BUTTONS)


def reminder_page():
	text = N_(
		"A new hero is called at {time}, if something is still unfinished.\n"
		"Hero, then Reminder - pick a time or turn it off\n"
		"/remind 07:30 - any other time (one call a day)\n"
		"/remind off - silence\n\n"
		"The call has the same buttons as Today, so you can mark a deed right there."
	)
	return tr(text, time=f"{DEFAULT_REMIND_AT:%H:%M}")


def habits_page():
	limits = game.BASE_LIMITS
	text = N_(
		"Start in 📋 Habits, then Add habit. Take a ready one or write your own "
		"(up to 50 characters) and pick how heavy it is.\n\n"
		"You may carry {active} habits and add {new} a day. Both grow by one at levels "
		"{first}, {second}, {third} and so on.\n\n"
		"Archive removes a habit from the list and asks first. Its current streak is lost, "
		"its history stays.\n"
		"The buttons of an old Today list work until midnight only."
	)
	return tr(
		text,
		active=limits.active,
		new=limits.new_per_day,
		first=game.LEVELS_PER_SLOT,
		second=game.LEVELS_PER_SLOT * 2,
		third=game.LEVELS_PER_SLOT * 3,
	)


DIFFICULTY_NAMES = {"easy": N_("Easy"), "medium": N_("Medium"), "hard": N_("Hard")}


def rewards_page():
	line = N_("{difficulty}: +{xp} XP, +{coins} coins, -{damage} HP if missed")
	lines = [
		tr(
			line,
			difficulty=tr(DIFFICULTY_NAMES[name]),
			xp=rule.xp,
			coins=rule.coins,
			damage=rule.damage,
		)
		for name, rule in game.RULES.items()
	]
	more = N_(
		"Every full 7 days of a streak add 10% XP, up to 50%.\n"
		"The next level needs 100 x level XP. A new level restores all HP.\n\n"
		"Undo gives the reward back. It is closed if the mark brought a new level "
		"or you have already spent the coins."
	)
	return "\n".join([*lines, "", tr(more)])


def midnight_page():
	text = N_(
		"A day ends at midnight in Dushanbe (UTC+5). Then you get the dawn report.\n\n"
		"Each missed habit costs HP and resets its streak. A shield takes one miss by itself.\n"
		"The day after a fully empty one costs no HP. Streaks still reset there, unless a shield "
		"saves them.\n"
		"The first mark after two empty days gives +{back} HP.\n"
		"If the bot itself was off at midnight, that day is not counted against you.\n\n"
		"At 0 HP you lose all XP and half your coins, keep your level and rise with {max} HP."
	)
	return tr(text, back=game.RETURN_HP, max=game.MAX_HP)


def classes_page():
	return tr("You choose a class once, when you awaken.") + "\n\n" + tr(CLASS_BONUSES)


def shop_page(items):
	lines = []
	for item in items:
		effect = item_effect(item["code"])
		price = tr("{item} - {price} coins", item=tr(item["title"]), price=item["price"])
		# only the first letter: capitalize() would turn "XP" into "xp"
		lines.append(f"{price}\n{effect[:1].upper()}{effect[1:]}")
	use = tr("Use a potion or a scroll from Hero, then Inventory, or with /inventory.")
	return "\n\n".join([tr("Buy in 🛒 Shop."), *lines, use])


def achievements_page():
	lines = [f"- {tr(achievement.title)}" for achievement in ACHIEVEMENTS]
	return "\n".join([tr("Earned once and kept forever. Hero shows yours."), "", *lines])


def commands_page():
	lines = [f"/{command} - {tr(description)}" for command, description in COMMANDS.items()]
	return "\n".join([*lines, "", tr("/top shows your hero's name to other players.")])


# the key is what a button carries, the value is (button label, page)
PAGES = {
	"basics": (N_("Basics"), intro_page),
	"buttons": (N_("Buttons"), buttons_page),
	"habits": (N_("Habits"), habits_page),
	"rewards": (N_("XP and coins"), rewards_page),
	"midnight": (N_("Midnight and HP"), midnight_page),
	"classes": (N_("Classes"), classes_page),
	"shop": (N_("Shop"), None),
	"achievements": (N_("Achievements"), achievements_page),
	"reminder": (N_("Reminder"), reminder_page),
	"commands": (N_("Commands"), commands_page),
}

LABELS = {section: label for section, (label, _) in PAGES.items()}


# Stands above the forms, so the menu button is never read as a name or a title.
@router.message(Command("about"))
@router.message(F.text.in_(GUIDE))
async def show_about(message: Message):
	await message.answer(intro_page(), reply_markup=about_kb(LABELS, "basics"))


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
