"""/stats and /top."""

from datetime import timedelta

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Open
from clock import today
from database.logs_repo import get_stats
from database.users_repo import get_place, get_top
from i18n import N_, tr

router = Router()


async def stats_text(pool, user_id):
	# both periods include today
	week_start = today() - timedelta(days=6)
	month_start = today() - timedelta(days=29)
	async with pool.acquire() as conn:
		rows = await get_stats(conn, user_id, week_start, month_start)

	if not rows:
		return tr("Your chronicle is empty.")
	line = N_("{title}: {week} in 7 days, {month} in 30 days")
	lines = [tr(line, title=r["title"], week=r["week"], month=r["month"]) for r in rows]
	return "\n".join([tr("Your chronicle:"), *lines])


async def top_text(pool, user_id):
	async with pool.acquire() as conn:
		heroes = await get_top(conn)
		place = await get_place(conn, user_id)

	line = N_("{place}. {name}, level {level}, {xp} XP")
	lines = [
		tr(line, place=h["place"], name=h["name"], level=h["level"], xp=h["xp"]) for h in heroes
	]
	yours = tr("Your place: {place}", place=place)
	return "\n".join([tr("Mightiest hunters:"), *lines, yours])


@router.message(StateFilter(None), Command("stats"))
async def show_stats(message: Message, pool):
	await message.answer(await stats_text(pool, message.from_user.id))


@router.message(StateFilter(None), Command("top"))
async def show_top(message: Message, pool):
	await message.answer(await top_text(pool, message.from_user.id))


@router.callback_query(Open.filter(F.page == "stats"))
async def open_stats(callback: CallbackQuery, pool):
	await callback.message.answer(await stats_text(pool, callback.from_user.id))
	await callback.answer()


@router.callback_query(Open.filter(F.page == "top"))
async def open_top(callback: CallbackQuery, pool):
	await callback.message.answer(await top_text(pool, callback.from_user.id))
	await callback.answer()
