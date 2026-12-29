"""Queries for the users table. One row is one hero."""


async def get_user(conn, user_id):
	return await conn.fetchrow("select * from users where telegram_id = $1", user_id)


async def lock_user(conn, user_id):
	"""Read the hero and hold the row until the transaction ends.

	Every change to a hero starts here, so two quick taps wait for each other
	and never overwrite each other's XP or coins.
	"""
	return await conn.fetchrow("select * from users where telegram_id = $1 for update", user_id)


async def add_user(conn, user_id, name, checked_day, hero_class="Warrior", language="en"):
	"""Return False if this player already has a hero."""
	added = await conn.fetchval(
		"""
		insert into users (telegram_id, name, checked_day, hero_class, language)
		values ($1, $2, $3, $4, $5)
		on conflict (telegram_id) do nothing
		returning telegram_id
		""",
		user_id,
		name,
		checked_day,
		hero_class,
		language,
	)
	return added is not None


async def save_progress(conn, user_id, level, xp, hp, coins):
	await conn.execute(
		"update users set level = $2, xp = $3, hp = $4, coins = $5 where telegram_id = $1",
		user_id,
		level,
		xp,
		hp,
		coins,
	)


async def set_hp(conn, user_id, hp):
	await conn.execute("update users set hp = $2 where telegram_id = $1", user_id, hp)


async def set_double_day(conn, user_id, day):
	await conn.execute("update users set double_day = $2 where telegram_id = $1", user_id, day)


async def get_lagging_users(conn, day):
	"""Players whose last counted day is earlier than the given one."""
	return await conn.fetch("select telegram_id from users where checked_day < $1", day)


async def set_checked_day(conn, user_id, day):
	await conn.execute("update users set checked_day = $2 where telegram_id = $1", user_id, day)


async def get_top(conn, limit=10):
	return await conn.fetch(
		"""
		select name, level, xp, rank() over (order by level desc, xp desc) as place
		from users
		order by place, telegram_id
		limit $1
		""",
		limit,
	)


async def get_place(conn, user_id):
	# the rank is counted over everyone first, and only then one player is picked
	return await conn.fetchval(
		"""
		select place
		from (
			select telegram_id, rank() over (order by level desc, xp desc) as place
			from users
		) as ranked
		where telegram_id = $1
		""",
		user_id,
	)


async def set_reminder(conn, user_id, remind_at, reminded_day):
	"""remind_at = None turns the reminder off."""
	await conn.execute(
		"update users set remind_at = $2, reminded_day = $3 where telegram_id = $1",
		user_id,
		remind_at,
		reminded_day,
	)


async def claim_reminders(conn, day, time):
	"""Players to remind now. Each one is returned only once a day."""
	# marking and selecting in one query leaves no gap for a second reminder
	return await conn.fetch(
		"""
		update users set reminded_day = $1
		where remind_at <= $2 and (reminded_day is null or reminded_day < $1)
		returning telegram_id
		""",
		day,
		time,
	)


async def get_language(conn, user_id):
	"""None for someone without a hero."""
	return await conn.fetchval("select language from users where telegram_id = $1", user_id)


async def set_language(conn, user_id, language):
	await conn.execute("update users set language = $2 where telegram_id = $1", user_id, language)


async def get_languages(conn):
	return await conn.fetch("select telegram_id, language from users order by telegram_id")
