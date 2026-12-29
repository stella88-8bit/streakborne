"""Queries only the admin panel needs."""


async def get_totals(conn, day):
	return await conn.fetchrow(
		"""
		select
			(select count(*) from users) as players,
			(select count(*) from habits where is_active) as habits,
			(select count(*) from habit_logs where day = $1) as marks
		""",
		day,
	)


async def get_players(conn, limit):
	return await conn.fetch(
		"select telegram_id, name, level, coins from users order by name, telegram_id limit $1",
		limit,
	)


async def get_player_ids(conn):
	rows = await conn.fetch("select telegram_id from users order by telegram_id")
	return [row["telegram_id"] for row in rows]


async def add_items(conn, user_id, code, quantity):
	"""Return False if there is no item with this code."""
	added = await conn.fetchval(
		"""
		insert into inventory (user_id, item_id, quantity)
		select $1, id, $3 from items where code = $2
		on conflict (user_id, item_id) do update set quantity = inventory.quantity + $3
		returning item_id
		""",
		user_id,
		code,
		quantity,
	)
	return added is not None


async def delete_player(conn, user_id):
	"""Run inside a transaction. Return False if there was no such hero."""
	# the order follows the foreign keys: rows that point at others go first
	await conn.execute(
		"delete from habit_logs where habit_id in (select id from habits where user_id = $1)",
		user_id,
	)
	await conn.execute("delete from habits where user_id = $1", user_id)
	await conn.execute("delete from inventory where user_id = $1", user_id)
	await conn.execute("delete from achievements where user_id = $1", user_id)
	deleted = await conn.fetchval(
		"delete from users where telegram_id = $1 returning telegram_id", user_id
	)
	return deleted is not None
