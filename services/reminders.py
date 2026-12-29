"""The daily reminder about unfinished habits."""

import logging

from clock import now
from database.logs_repo import get_today
from database.users_repo import claim_reminders, set_reminder
from services.notify import notify


async def schedule_reminder(pool, user_id, remind_at):
	"""Set the daily time, or turn the reminder off with None."""
	moment = now()
	# a time that has already passed today starts tomorrow
	passed = remind_at is not None and remind_at <= moment.time()
	async with pool.acquire() as conn:
		await set_reminder(conn, user_id, remind_at, moment.date() if passed else None)


async def send_reminders(bot, pool):
	moment = now()
	async with pool.acquire() as conn:
		users = await claim_reminders(conn, moment.date(), moment.time())

	for user in users:
		# everyone is already claimed, so one failure must not cost the others their reminder
		try:
			await remind(bot, pool, user["telegram_id"], moment.date())
		except Exception:
			logging.exception("could not remind %s", user["telegram_id"])


async def remind(bot, pool, user_id, day):
	async with pool.acquire() as conn:
		habits = await get_today(conn, user_id, day)
	left = [habit["title"] for habit in habits if not habit["done"]]
	if left:
		await notify(bot, user_id, "The candle flickers. Unfinished:\n" + "\n".join(left))
