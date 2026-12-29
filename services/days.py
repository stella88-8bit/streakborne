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
from database.pulse_repo import is_offline
from database.shop_repo import use_item
from database.users_repo import (
	get_lagging_users,
	lock_user,
	save_progress,
	set_checked_day,
)
from i18n import speak, tr
from services.notify import notify
from services.pulse import beat, day_before


async def close_days(bot, pool):
	"""Close past days for everyone who is behind."""
	# every minute, even when nobody is behind: this is how a silence gets noticed
	await beat(pool)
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
	# a silence has to be written down before any of its days is judged
	await beat(pool)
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
	# the bot was off at that midnight, so the player had no way to finish the day
	if await is_offline(conn, day):
		await set_checked_day(conn, user_id, day)
		return []

	missed = await get_missed(conn, user_id, day)
	done = await count_logs(conn, user_id, day)
	# after a fully empty day the next one costs no HP, so coming back is never worse
	gentle = await was_empty_before(conn, user_id, day)

	# before any reset, so a streak that breaks today is remembered
	await update_best_streaks(conn, user_id)
	lost, shielded = await punish(conn, hero, missed, gentle)
	died = await hurt(conn, hero, lost)
	await set_checked_day(conn, user_id, day)

	total = done + len(missed)
	if total == 0:
		return []
	report = []
	# the player is still away: there is nothing to count for them
	if done or not gentle:
		report.append(
			tr("Dawn. Yesterday: {done} of {total}, -{lost} HP", done=done, total=total, lost=lost)
		)
	if shielded:
		report.append(tr("Your shield took the blow."))
	if died:
		report.append(tr("Your flame has gone out. Rise again, hunter."))
	return report


async def was_empty_before(conn, user_id, day):
	"""Was the previous day missed in full? Then this one hurts no more."""
	before = await day_before(conn, user_id, day)
	return not await count_logs(conn, user_id, before) and await has_habit_before(
		conn, user_id, before
	)


async def punish(conn, hero, missed, gentle):
	"""Spend shields and break streaks. Return (lost HP, was a shield used).

	A gentle day costs no HP, so a shield is spent there only to save a living streak.
	"""
	lost = 0
	shielded = False
	for habit in missed:
		worth_saving = habit["streak"] or not gentle
		if worth_saving and await use_item(conn, hero["telegram_id"], "shield"):
			shielded = True
			continue
		await set_streak(conn, hero["telegram_id"], habit["id"], 0)
		if not gentle:
			lost += game.damage(habit["difficulty"], hero["hero_class"])
	return lost, shielded


async def hurt(conn, hero, lost):
	"""Take HP away. Return True if the hero died."""
	if not lost:
		return False
	hp, xp, coins, died = game.take_damage(hero["hp"], hero["xp"], hero["coins"], lost)
	await save_progress(conn, hero["telegram_id"], hero["level"], xp, hp, coins)
	return died
