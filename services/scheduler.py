"""Background work: runs next to the bot and repeats at the start of every minute."""

import asyncio
import logging

import clock
from services.days import close_days
from services.reminders import send_reminders

JOBS = (close_days, send_reminders)


def until_next_minute():
	moment = clock.now()
	return 60 - moment.second - moment.microsecond / 1_000_000


async def run_forever(bot, pool):
	while True:
		for job in JOBS:
			# an error in one job must stop neither the other job nor the loop
			try:
				await job(bot, pool)
			except Exception:
				logging.exception("%s failed", job.__name__)
		# a pause of 60 seconds would drift and sometimes skip 23:59 altogether
		await asyncio.sleep(until_next_minute())
