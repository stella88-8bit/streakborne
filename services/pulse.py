"""Was the bot running? A day it slept through is held against nobody."""

from datetime import timedelta

import clock
from database.logs_repo import count_logs
from database.pulse_repo import add_offline_days, is_offline, lock_pulse, set_pulse

# a longer silence means the bot was stopped or the computer slept
MAX_SILENCE = timedelta(minutes=5)


async def beat(pool):
	"""Note that the bot is running now. After a silence, remember the days it missed."""
	moment = clock.now()
	async with pool.acquire() as conn, conn.transaction():
		seen = await lock_pulse(conn)
		if seen and moment - seen > MAX_SILENCE:
			# a day is lost to the player when its midnight passes in the silence
			await add_offline_days(conn, seen.astimezone(clock.GAME_ZONE).date(), moment.date())
		await set_pulse(conn, moment)


async def day_before(conn, user_id, day):
	"""The previous day that tells something about the player.

	A day with the bot off and no mark tells nothing, so it is skipped.
	"""
	before = day - timedelta(days=1)
	while await is_offline(conn, before) and not await count_logs(conn, user_id, before):
		before -= timedelta(days=1)
	return before
