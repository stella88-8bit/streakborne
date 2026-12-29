"""Adding and archiving habits."""

from clock import today
from database.habits_repo import (
	add_habit,
	archive_habit,
	count_active,
	count_created,
	has_active_habit,
)
from database.users_repo import lock_user
from services.refusal import Refusal
from texts import NOT_AWAKENED, NOT_YOURS

MAX_ACTIVE = 10
MAX_NEW_PER_DAY = 3


async def check_limits(conn, user_id, day):
	"""Refuse if the player cannot add one more habit."""
	if await count_active(conn, user_id) >= MAX_ACTIVE:
		raise Refusal(f"You already carry {MAX_ACTIVE} oaths.")
	if await count_created(conn, user_id, day) >= MAX_NEW_PER_DAY:
		raise Refusal(f"No more than {MAX_NEW_PER_DAY} new oaths in one day.")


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
