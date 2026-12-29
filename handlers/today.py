"""Today: the list of habits, the mark and Undo."""

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Done, Undo
from clock import today
from database.logs_repo import get_today
from handlers.helpers import redraw
from i18n import N_, tr, variants
from keyboards import TODAY, add_habit_kb, today_kb
from services import deeds
from services.refusal import Refusal
from texts import COLD_BUTTON, REMINDER_TITLE, TODAY_TITLE

router = Router()


async def load_habits(pool, user_id, day):
	async with pool.acquire() as conn:
		return await get_today(conn, user_id, day)


def check_day(day):
	"""Refuse a button from another day's message."""
	if day != today():
		raise Refusal(tr(COLD_BUTTON), alert=False)


async def show_current(callback, pool, day):
	"""Redraw the list under the tapped button: an older message may be out of date."""
	# "Mark it" under a new habit uses the same button, but that message is not the list
	text = callback.message.text if isinstance(callback.message, Message) else None
	# the list may have been sent before the language was changed
	titles = (*variants(TODAY_TITLE), *variants(REMINDER_TITLE))
	if text and text.startswith(titles):
		habits = await load_habits(pool, callback.from_user.id, day)
		await redraw(callback, today_kb(habits, day))


def describe(deed):
	"""Turn a Deed into the reply for the player."""
	lines = [
		tr(
			"+{xp} XP, +{coins} coins, streak {streak}. Well hunted.",
			xp=deed.xp,
			coins=deed.coins,
			streak=deed.streak,
		)
	]
	if deed.return_hp:
		lines.append(tr("The flame is low, not gone. +{hp} HP", hp=deed.return_hp))
	if deed.level_up:
		lines.append(tr("Level {level}. Your wounds close.", level=deed.level))
	if deed.new_limits:
		active, new_per_day = deed.new_limits
		grow = N_("Your oaths grow: {active} at once, {new} new a day.")
		lines.append(tr(grow, active=active, new=new_per_day))
	lines += [tr("Achievement earned: {title}", title=tr(title)) for title in deed.achievements]
	return "\n".join(lines)


def describe_undo(undone):
	"""A line that stays in the chat, so the reward above is not read as still counted."""
	text = tr("The deed is undone. -{xp} XP, -{coins} coins", xp=undone.xp, coins=undone.coins)
	if undone.hp:
		text += f", -{undone.hp} HP"
	return text + "."


# StateFilter(None): during a form the menu button gets the form reminder instead.
@router.message(StateFilter(None), F.text.in_(TODAY))
async def show_today(message: Message, pool):
	day = today()
	habits = await load_habits(pool, message.from_user.id, day)
	if not habits:
		await message.answer(tr("You have sworn no oaths."), reply_markup=add_habit_kb())
		return
	await message.answer(tr(TODAY_TITLE), reply_markup=today_kb(habits, day))


@router.callback_query(Done.filter())
async def mark(callback: CallbackQuery, callback_data: Done, pool):
	day = callback_data.day
	check_day(day)
	try:
		deed = await deeds.mark(pool, callback.from_user.id, callback_data.habit_id, day)
	except Refusal:
		# already marked or archived since this message was sent
		await show_current(callback, pool, day)
		raise

	await show_current(callback, pool, day)
	await callback.message.answer(describe(deed))
	await callback.answer()


@router.callback_query(Undo.filter())
async def undo(callback: CallbackQuery, callback_data: Undo, pool):
	day = callback_data.day
	check_day(day)
	try:
		undone = await deeds.undo(pool, callback.from_user.id, callback_data.habit_id, day)
	except Refusal:
		await show_current(callback, pool, day)
		raise

	await show_current(callback, pool, day)
	await callback.message.answer(describe_undo(undone))
	await callback.answer()
