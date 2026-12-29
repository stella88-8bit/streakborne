"""Queries for the pulse and offline_days tables: when the bot was running."""


async def lock_pulse(conn):
	"""The last sign of life, held until the transaction ends. None before the first one."""
	return await conn.fetchval("select seen_at from pulse for update")


async def set_pulse(conn, moment):
	await conn.execute(
		"""
		insert into pulse (id, seen_at) values (1, $1)
		on conflict (id) do update set seen_at = excluded.seen_at
		""",
		moment,
	)


async def add_offline_days(conn, first, after):
	"""Every day from "first" up to, but not including, "after"."""
	await conn.execute(
		"""
		insert into offline_days (day)
		select d::date from generate_series($1::date, $2::date - 1, interval '1 day') as d
		on conflict (day) do nothing
		""",
		first,
		after,
	)


async def is_offline(conn, day):
	return await conn.fetchval("select exists(select 1 from offline_days where day = $1)", day)
