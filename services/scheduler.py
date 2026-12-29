"""Background work: runs next to the bot and repeats every minute."""

import asyncio
import logging

from services.days import close_days
from services.reminders import send_reminders

JOBS = (close_days, send_reminders)


async def run_forever(bot, pool):
	while True:
		for job in JOBS:
			# an error in one job must stop neither the other job nor the loop
			try:
				await job(bot, pool)
			except Exception:
				logging.exception("%s failed", job.__name__)
		await asyncio.sleep(60)
