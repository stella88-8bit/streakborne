"""Hero: the character sheet."""

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.types import Message

from database.habits_repo import count_active, get_best_streak
from database.users_repo import get_user
from game import MAX_HP, habit_limits, xp_to_next
from i18n import N_, tr
from keyboards import HERO, hero_kb
from services.achievements import earned

router = Router()

CLASS_NAMES = {"Warrior": N_("Warrior"), "Mage": N_("Mage"), "Rogue": N_("Rogue")}


@router.message(StateFilter(None), F.text.in_(HERO))
async def show_hero(message: Message, pool):
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)
		best = await get_best_streak(conn, message.from_user.id)
		titles = await earned(conn, message.from_user.id)
		active = await count_active(conn, message.from_user.id)

	limits = habit_limits(hero["level"])

	sheet = [
		tr("{name}, level {level}", name=hero["name"], level=hero["level"]),
		tr("Class: {hero_class}", hero_class=tr(CLASS_NAMES[hero["hero_class"]])),
		f"XP: {hero['xp']}/{xp_to_next(hero['level'])}",
		f"HP: {hero['hp']}/{MAX_HP}",
		tr("Coins: {coins}", coins=hero["coins"]),
		tr("Best streak: {streak}", streak=best),
		tr(
			"Oaths: {active}/{limit}, new a day: {new}",
			active=active,
			limit=limits.active,
			new=limits.new_per_day,
		),
		tr("Achievements: {titles}", titles=", ".join(map(tr, titles)) or tr("none yet")),
	]
	await message.answer("\n".join(sheet), reply_markup=hero_kb())
