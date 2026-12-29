"""Adding and archiving habits."""

import game
from clock import today
from database.habits_repo import (
	add_habit,
	archive_habit,
	count_active,
	count_created,
	has_active_habit,
)
from database.users_repo import get_user, lock_user
from services.refusal import Refusal
from texts import NOT_AWAKENED, NOT_YOURS


async def check_limits(conn, user_id, day):
	"""Refuse if the player cannot add one more habit."""
	hero = await get_user(conn, user_id)
	limits = game.habit_limits(hero["level"])
	if await count_active(conn, user_id) >= limits.active:
		raise Refusal(f"You already carry {limits.active} oaths.")
	if await count_created(conn, user_id, day) >= limits.new_per_day:
		raise Refusal(f"No more than {limits.new_per_day} new oaths in one day.")


async def swear(pool, user_id, title, difficulty, unique=False):
	"""Add a habit. Return (habit_id, day). unique=True refuses a title that is already active."""
	day = today()
	async with pool.acquire() as conn, conn.transaction():
		# without the lock two quick taps could both pass the limit
		if not await lock_user(conn, user_id):
			raise Refusal(NOT_AWAKENED)
		if unique and await has_active_habit(conn, user_id, title):
			raise Refusal("This oath is already sworn.")
		await check_limits(conn, user_id, day)
		return await add_habit(conn, user_id, title, difficulty, day), day


async def release(pool, user_id, habit_id):
	"""Archive a habit. Its streak is lost, its history stays."""
	async with pool.acquire() as conn, conn.transaction():
		# the lock waits for a mark of the same habit that is still being saved
		await lock_user(conn, user_id)
		if not await archive_habit(conn, user_id, habit_id):
			raise Refusal(NOT_YOURS)
