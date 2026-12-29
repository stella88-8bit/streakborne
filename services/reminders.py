"""The daily reminder about unfinished habits."""

import logging
from datetime import time

from clock import now
from database.logs_repo import get_today
from database.users_repo import claim_reminders, get_language, set_reminder
from i18n import N_, speak, tr
from keyboards import today_kb
from services.notify import notify
from texts import REMINDER_TITLE

# a new hero is called in the evening, while the streaks can still be saved
DEFAULT_REMIND_AT = time(21)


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
	"""Call a player if something is unfinished. Return True if there was something."""
	async with pool.acquire() as conn:
		habits = await get_today(conn, user_id, day)
		code = await get_language(conn, user_id)
	with speak(code or "en"):
		left = [describe(habit) for habit in habits if not habit["done"]]
		if left:
			text = "\n".join([tr(REMINDER_TITLE), *left])
			# the same buttons as in Today, so a deed can be marked right here
			await notify(bot, user_id, text, today_kb(habits, day))
	return bool(left)


def describe(habit):
	"""The title, and the streak that is at stake if there is one."""
	if habit["streak"]:
		line = N_("{title} (streak {streak})")
		return tr(line, title=habit["title"], streak=habit["streak"])
	return habit["title"]
