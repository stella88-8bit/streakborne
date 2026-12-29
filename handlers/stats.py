"""/stats and /top."""

from datetime import timedelta

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Open
from clock import today
from database.logs_repo import get_stats
from database.users_repo import get_place, get_top

router = Router()


async def stats_text(pool, user_id):
	# both periods include today
	week_start = today() - timedelta(days=6)
	month_start = today() - timedelta(days=29)
	async with pool.acquire() as conn:
		rows = await get_stats(conn, user_id, week_start, month_start)

	if not rows:
		return "Your chronicle is empty."
	lines = [f"{r['title']}: {r['week']} in 7 days, {r['month']} in 30 days" for r in rows]
	return "Your chronicle:\n" + "\n".join(lines)


async def top_text(pool, user_id):
	async with pool.acquire() as conn:
		heroes = await get_top(conn)
		place = await get_place(conn, user_id)

	lines = [f"{h['place']}. {h['name']}, level {h['level']}, {h['xp']} XP" for h in heroes]
	return "\n".join(["Mightiest hunters:", *lines, f"Your place: {place}"])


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
