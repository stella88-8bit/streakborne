"""Closing past days: penalties for missed habits and the dawn report."""

import logging
from datetime import timedelta

import game
from clock import yesterday
from database.habits_repo import (
	get_missed,
	has_habit_before,
	set_streak,
	update_best_streaks,
)
from database.logs_repo import count_logs
from database.shop_repo import use_item
from database.users_repo import (
	get_lagging_users,
	lock_user,
	save_progress,
	set_checked_day,
)
from i18n import speak, tr
from services.notify import notify


async def close_days(bot, pool):
	"""Close past days for everyone who is behind."""
	async with pool.acquire() as conn:
		users = await get_lagging_users(conn, yesterday())

	for user in users:
		# one broken player must not stop the others
		try:
			await close_user(bot, pool, user["telegram_id"])
		except Exception:
			logging.exception("could not close days for %s", user["telegram_id"])


async def close_user(bot, pool, user_id):
	"""Close every unfinished day up to yesterday, in order, one transaction per day."""
	last_day = yesterday()
	while True:
		async with pool.acquire() as conn, conn.transaction():
			# checked_day is read under the lock, so no day is ever counted twice
			hero = await lock_user(conn, user_id)
			if not hero or hero["checked_day"] >= last_day:
				return
			with speak(hero["language"]):
				report = await close_day(conn, hero, hero["checked_day"] + timedelta(days=1))

		# sent after the commit, because a message cannot be rolled back
		for text in report:
			await notify(bot, user_id, text)


async def close_day(conn, hero, day):
	"""Apply one day to one hero. Return the messages for the player."""
	user_id = hero["telegram_id"]
	missed = await get_missed(conn, user_id, day)
	done = await count_logs(conn, user_id, day)
	sleepy = done == 0 and await was_empty_before(conn, user_id, day)

	# before any reset, so a streak that breaks today is remembered
	await update_best_streaks(conn, user_id)
	if sleepy:
		lost, shielded, died = 0, False, False
		for habit in missed:
			await set_streak(conn, user_id, habit["id"], 0)
	else:
		lost, shielded = await punish(conn, hero, missed)
		died = await hurt(conn, hero, lost)
	await set_checked_day(conn, user_id, day)

	total = done + len(missed)
	if sleepy or total == 0:
		return []
	report = [
		tr("Dawn. Yesterday: {done} of {total}, -{lost} HP", done=done, total=total, lost=lost)
	]
	if shielded:
		report.append(tr("Your shield took the blow."))
	if died:
		report.append(tr("Your flame has gone out. Rise again, hunter."))
	return report


async def was_empty_before(conn, user_id, day):
	"""Was the previous day already missed in full? Then a second one hurts no more."""
	before = day - timedelta(days=1)
	return not await count_logs(conn, user_id, before) and await has_habit_before(
		conn, user_id, before
	)


async def punish(conn, hero, missed):
	"""Spend shields and break streaks. Return (lost HP, was a shield used)."""
	lost = 0
	shielded = False
	for habit in missed:
		if await use_item(conn, hero["telegram_id"], "shield"):
			shielded = True
			continue
		await set_streak(conn, hero["telegram_id"], habit["id"], 0)
		lost += game.damage(habit["difficulty"], hero["hero_class"])
	return lost, shielded


async def hurt(conn, hero, lost):
	"""Take HP away. Return True if the hero died."""
	if not lost:
		return False
	hp, xp, coins, died = game.take_damage(hero["hp"], hero["xp"], hero["coins"], lost)
	await save_progress(conn, hero["telegram_id"], hero["level"], xp, hp, coins)
	return died
