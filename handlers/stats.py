"""/stats and /top."""

from datetime import timedelta

from aiogram import Router
from aiogram.filters import Command, StateFilter
from aiogram.types import Message

from clock import today
from database.logs_repo import get_stats
from database.users_repo import get_place, get_top

router = Router()


@router.message(StateFilter(None), Command("stats"))
async def show_stats(message: Message, pool):
	# both periods include today
	week_start = today() - timedelta(days=6)
	month_start = today() - timedelta(days=29)
	async with pool.acquire() as conn:
		rows = await get_stats(conn, message.from_user.id, week_start, month_start)

	if not rows:
		await message.answer("Your chronicle is empty.")
		return
	lines = [f"{r['title']}: {r['week']} in 7 days, {r['month']} in 30 days" for r in rows]
	await message.answer("Your chronicle:\n" + "\n".join(lines))


@router.message(StateFilter(None), Command("top"))
async def show_top(message: Message, pool):
	async with pool.acquire() as conn:
		heroes = await get_top(conn)
		place = await get_place(conn, message.from_user.id)

	lines = [f"{h['place']}. {h['name']}, level {h['level']}, {h['xp']} XP" for h in heroes]
	await message.answer("\n".join(["Mightiest hunters:", *lines, f"Your place: {place}"]))
