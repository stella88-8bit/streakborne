"""Queries for the habits table.

Every query is limited to the owner, so a forged button cannot touch another player's habit.
"""


async def add_habit(conn, user_id, title, difficulty, day):
	"""Return the id of the new habit."""
	return await conn.fetchval(
		"""
		insert into habits (user_id, title, difficulty, created_day)
		values ($1, $2, $3, $4)
		returning id
		""",
		user_id,
		title,
		difficulty,
		day,
	)


async def get_habits(conn, user_id):
	return await conn.fetch(
		"select * from habits where user_id = $1 and is_active order by id", user_id
	)


async def has_active_habit(conn, user_id, titles):
	"""Is one of these titles already active?"""
	return await conn.fetchval(
		"""
		select exists(
			select 1 from habits where user_id = $1 and title = any($2::text[]) and is_active
		)
		""",
		user_id,
		list(titles),
	)


async def count_active(conn, user_id):
	return await conn.fetchval(
		"select count(*) from habits where user_id = $1 and is_active", user_id
	)


async def count_created(conn, user_id, day):
	"""Habits created on one day."""
	# archived habits count too, or archiving would reset the daily limit
	return await conn.fetchval(
		"select count(*) from habits where user_id = $1 and created_day = $2",
		user_id,
		day,
	)


async def archive_habit(conn, user_id, habit_id):
	"""Return False for someone else's, unknown or already archived habit."""
	archived = await conn.fetchval(
		"""
		update habits set is_active = false, best_streak = greatest(best_streak, streak), streak = 0
		where id = $1 and user_id = $2 and is_active
		returning id
		""",
		habit_id,
		user_id,
	)
	return archived is not None


async def get_habit(conn, user_id, habit_id):
	"""None for someone else's, unknown or archived habit."""
	return await conn.fetchrow(
		"select * from habits where id = $1 and user_id = $2 and is_active",
		habit_id,
		user_id,
	)


async def set_streak(conn, user_id, habit_id, streak):
	await conn.execute(
		"update habits set streak = $3 where id = $1 and user_id = $2",
		habit_id,
		user_id,
		streak,
	)


async def has_habit_before(conn, user_id, day):
	"""Is there an active habit old enough to be missed on this day?"""
	return await conn.fetchval(
		"select exists(select 1 from habits where user_id = $1 and is_active and created_day < $2)",
		user_id,
		day,
	)


async def get_best_streak(conn, user_id):
	"""The longest streak the player has ever had in one habit."""
	# a running streak counts even before the day is closed
	return await conn.fetchval(
		"select coalesce(max(greatest(best_streak, streak)), 0) from habits where user_id = $1",
		user_id,
	)


async def get_missed(conn, user_id, day):
	"""Active habits without a mark on this day."""
	# a habit created on that day cannot be missed yet
	return await conn.fetch(
		"""
		select h.*
		from habits h
		left join habit_logs l on l.habit_id = h.id and l.day = $2
		where h.user_id = $1 and h.is_active and h.created_day < $2 and l.habit_id is null
		order by h.id
		""",
		user_id,
		day,
	)


async def update_best_streaks(conn, user_id):
	"""Remember the current streaks if they are records."""
	await conn.execute(
		"update habits set best_streak = greatest(best_streak, streak) where user_id = $1",
		user_id,
	)
