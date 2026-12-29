"""Hero: the character sheet."""

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.types import Message

from database.habits_repo import get_best_streak
from database.users_repo import get_user
from game import MAX_HP, xp_to_next
from services.achievements import earned

router = Router()


@router.message(StateFilter(None), F.text == "Hero")
async def show_hero(message: Message, pool):
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)
		best = await get_best_streak(conn, message.from_user.id)
		titles = await earned(conn, message.from_user.id)

	await message.answer(
		f"{hero['name']}, level {hero['level']}\n"
		f"Class: {hero['hero_class']}\n"
		f"XP: {hero['xp']}/{xp_to_next(hero['level'])}\n"
		f"HP: {hero['hp']}/{MAX_HP}\n"
		f"Coins: {hero['coins']}\n"
		f"Best streak: {best}\n"
		f"Achievements: {', '.join(titles) or 'none yet'}"
	)
