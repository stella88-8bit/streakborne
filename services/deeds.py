"""Marking a habit as done, and taking the mark back."""

from dataclasses import dataclass, field

import game
from database.habits_repo import get_habit, has_habit_before, set_streak
from database.logs_repo import (
	add_log,
	count_logs,
	delete_log,
	get_log,
	move_return_hp,
)
from database.users_repo import lock_user, save_progress
from i18n import tr
from services.achievements import award
from services.pulse import day_before
from services.refusal import Refusal
from texts import COLD_BUTTON, NOT_AWAKENED, NOT_YOURS


@dataclass
class Deed:
	"""What one mark gave the player."""

	xp: int
	coins: int
	streak: int
	level: int
	level_up: bool
	return_hp: int
	achievements: list = field(default_factory=list)
	# set only when the new level widens the limits
	new_limits: game.Limits | None = None


@dataclass
class Undone:
	"""What one Undo really took back."""

	xp: int
	coins: int
	hp: int


async def lock_open_day(conn, user_id, habit_id, day):
	"""Lock the hero and return (hero, habit), if this day can still be changed."""
	hero = await lock_user(conn, user_id)
	if not hero:
		raise Refusal(tr(NOT_AWAKENED))
	# midnight may have passed while we waited for the lock: that day is already judged
	if hero["checked_day"] >= day:
		raise Refusal(tr(COLD_BUTTON), alert=False)
	habit = await get_habit(conn, user_id, habit_id)
	if not habit:
		raise Refusal(tr(NOT_YOURS))
	return hero, habit


async def is_comeback(conn, user_id, day):
	"""Is this the first mark after two empty days on which habits were missed?"""
	last = await day_before(conn, user_id, day)
	earlier = await day_before(conn, user_id, last)
	for checked in (day, last, earlier):
		if await count_logs(conn, user_id, checked):
			return False
	# a habit older than both days was missed on each of them
	return await has_habit_before(conn, user_id, earlier)


async def mark(pool, user_id, habit_id, day):
	"""Mark a habit as done and reward the hero. Return a Deed."""
	# the mark, the streak and the hero change together or not at all
	async with pool.acquire() as conn, conn.transaction():
		hero, habit = await lock_open_day(conn, user_id, habit_id, day)

		# the streak bonus already counts this mark
		streak = habit["streak"] + 1
		xp, coins = game.reward(habit["difficulty"], streak, hero["hero_class"])
		if hero["double_day"] == day:
			xp *= 2
		level, new_xp, level_up = game.add_xp(hero["level"], hero["xp"], xp)

		hp = hero["hp"]
		if await is_comeback(conn, user_id, day):
			hp = game.heal(hp, game.RETURN_HP)
		# the real gain, which is smaller near the maximum: Undo takes back exactly this
		return_hp = hp - hero["hp"]

		if not await add_log(conn, habit_id, day, xp, coins, level_up, return_hp):
			raise Refusal(tr("This deed is already done."), alert=False)
		await set_streak(conn, user_id, habit_id, streak)
		await save_progress(
			conn,
			user_id,
			level,
			new_xp,
			game.MAX_HP if level_up else hp,
			hero["coins"] + coins,
		)
		achievements = await award(conn, user_id, streak, level)

	limits = game.habit_limits(level)
	widened = limits if limits != game.habit_limits(hero["level"]) else None
	return Deed(xp, coins, streak, level, level_up, return_hp, achievements, widened)


async def undo(pool, user_id, habit_id, day):
	"""Delete today's mark and take back what it gave, except achievements. Return Undone."""
	async with pool.acquire() as conn, conn.transaction():
		hero, habit = await lock_open_day(conn, user_id, habit_id, day)
		log = await get_log(conn, habit_id, day)
		if not log:
			raise Refusal(tr(COLD_BUTTON), alert=False)
		if not game.can_undo(hero, log):
			raise Refusal(tr("What is done cannot be undone."))

		await delete_log(conn, habit_id, day)
		hp = hero["hp"]
		# the comeback bonus stays while another mark of the day can carry it
		if log["hp"] and not await move_return_hp(conn, user_id, day, log["hp"]):
			# a hero is never left dead, so less HP may be taken than the mark gave
			hp = max(hp - log["hp"], 1)
		await set_streak(conn, user_id, habit_id, max(habit["streak"] - 1, 0))
		await save_progress(
			conn,
			user_id,
			hero["level"],
			hero["xp"] - log["xp"],
			hp,
			hero["coins"] - log["coins"],
		)

	return Undone(log["xp"], log["coins"], hero["hp"] - hp)
