"""Habits: the list, ready-made habits, the "add" form and the archive."""

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from callbacks import (
	ADD_HABIT,
	WRITE_OWN,
	Archive,
	ChooseDifficulty,
	Drop,
	Habits,
	ReadyHabit,
)
from clock import today
from database.habits_repo import get_habit, get_habits
from handlers.helpers import clean_line, redraw
from i18n import N_, tr, variants
from keyboards import (
	HABITS,
	HERO,
	SHOP,
	TODAY,
	cancel_kb,
	difficulty_kb,
	done_kb,
	drop_kb,
	habits_kb,
	main_kb,
	release_kb,
)
from services.habits import check_limits, release, swear
from services.refusal import Refusal
from states import NewHabit
from texts import COLD_BUTTON, NOT_YOURS

router = Router()

MAX_TITLE = 50

# code in the button -> (title, difficulty)
READY = {
	"read": (N_("Read 10 pages"), "medium"),
	"walk": (N_("Walk 20 minutes"), "medium"),
	"water": (N_("Drink water"), "easy"),
}


# the values the database holds, listed so that they can be translated
DIFFICULTY_NAMES = {"easy": N_("easy"), "medium": N_("medium"), "hard": N_("hard")}


async def habits_screen(pool, user_id):
	"""Return (text, keyboard)."""
	async with pool.acquire() as conn:
		habits = await get_habits(conn, user_id)
	if not habits:
		return tr("You have sworn no oaths."), habits_kb(habits)
	line = N_("{title} ({difficulty}), streak {streak}")
	lines = [
		tr(
			line,
			title=h["title"],
			difficulty=tr(DIFFICULTY_NAMES[h["difficulty"]]),
			streak=h["streak"],
		)
		for h in habits
	]
	return "\n".join([tr("Your oaths:"), *lines]), habits_kb(habits)


# Stays above the form steps, so the menu button is never read as a title.
@router.message(F.text.in_(HABITS))
async def show_habits(message: Message, state: FSMContext, pool):
	await state.clear()
	text, keyboard = await habits_screen(pool, message.from_user.id)
	await message.answer(text, reply_markup=keyboard)


@router.callback_query(ReadyHabit.filter())
async def add_ready(callback: CallbackQuery, callback_data: ReadyHabit, pool):
	name, difficulty = READY[callback_data.code]
	title = tr(name)
	habit_id, day = await swear(
		pool, callback.from_user.id, title, difficulty, unique=variants(name)
	)
	await callback.message.answer(
		tr("The oath is sworn: {title}. Already done? Mark it.", title=title),
		reply_markup=done_kb(habit_id, day),
	)
	await callback.answer()


@router.callback_query(F.data.in_({ADD_HABIT, WRITE_OWN}))
async def ask_title(callback: CallbackQuery, state: FSMContext, pool):
	# refuse before the form, not after the player has filled it in
	async with pool.acquire() as conn:
		await check_limits(conn, callback.from_user.id, today())

	await state.set_state(NewHabit.title)
	await callback.message.answer(
		tr("Name your oath (up to {limit} characters).", limit=MAX_TITLE),
		reply_markup=cancel_kb(),
	)
	await callback.answer()


# Commands and menu buttons fall through instead of becoming a title.
@router.message(
	NewHabit.title,
	F.text,
	~F.text.startswith("/"),
	~F.text.in_({*TODAY, *HERO, *SHOP}),
)
async def ask_difficulty(message: Message, state: FSMContext):
	title = clean_line(message.text)
	if not 1 <= len(title) <= MAX_TITLE:
		await message.answer(
			tr("An oath must be 1-{limit} characters. Try again.", limit=MAX_TITLE)
		)
		return

	await state.update_data(title=title)
	await state.set_state(NewHabit.difficulty)
	await message.answer(tr("How heavy is this oath?"), reply_markup=difficulty_kb())


@router.callback_query(NewHabit.difficulty, ChooseDifficulty.filter())
async def add_own(
	callback: CallbackQuery, callback_data: ChooseDifficulty, state: FSMContext, pool, admins
):
	title = await state.get_value("title")
	# leave the form first, so a second tap cannot add the habit twice
	await state.clear()
	if not title:
		raise Refusal(tr(COLD_BUTTON), alert=False)

	menu = main_kb(callback.from_user.id in admins)
	try:
		habit_id, day = await swear(pool, callback.from_user.id, title, callback_data.difficulty)
	except Refusal as refusal:
		# answered here, because the form is over and the menu has to come back
		await callback.message.answer(refusal.text, reply_markup=menu)
	else:
		# two messages: one brings the menu back, the other carries the button
		await callback.message.answer(
			tr("The oath is sworn: {title}.", title=title), reply_markup=menu
		)
		await callback.message.answer(
			tr("Already done? Mark it."), reply_markup=done_kb(habit_id, day)
		)
	await callback.answer()


@router.callback_query(Habits.filter(F.action == "list"))
async def back_to_list(callback: CallbackQuery, pool):
	text, keyboard = await habits_screen(pool, callback.from_user.id)
	await redraw(callback, keyboard, text)
	await callback.answer()


@router.callback_query(Habits.filter(F.action == "archive"))
async def choose_to_archive(callback: CallbackQuery, pool):
	async with pool.acquire() as conn:
		habits = await get_habits(conn, callback.from_user.id)
	await redraw(callback, release_kb(habits), tr("Which oath do you release?"))
	await callback.answer()


@router.callback_query(Archive.filter())
async def ask_to_archive(callback: CallbackQuery, callback_data: Archive, pool):
	async with pool.acquire() as conn:
		habit = await get_habit(conn, callback.from_user.id, callback_data.habit_id)
	if not habit:
		raise Refusal(tr(NOT_YOURS))
	text = tr(
		'Archive "{title}"? Its streak ({streak}) will be lost, the history stays.',
		title=habit["title"],
		streak=habit["streak"],
	)
	await redraw(callback, drop_kb(habit["id"]), text)
	await callback.answer()


@router.callback_query(Drop.filter())
async def archive(callback: CallbackQuery, callback_data: Drop, pool):
	await release(pool, callback.from_user.id, callback_data.habit_id)
	text, keyboard = await habits_screen(pool, callback.from_user.id)
	await redraw(callback, keyboard, text)
	await callback.answer(tr("The oath is released."))
