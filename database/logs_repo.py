"""Queries for the habit_logs table. One row is one mark: a habit done on a day."""


async def get_today(conn, user_id, day):
	"""Active habits with a "done" flag for the day."""
	# the day condition sits in "on": in "where" it would hide unmarked habits
	return await conn.fetch(
		"""
		select h.id, h.title, h.streak, l.habit_id is not null as done
		from habits h
		left join habit_logs l on l.habit_id = h.id and l.day = $2
		where h.user_id = $1 and h.is_active
		order by h.id
		""",
		user_id,
		day,
	)


async def get_log(conn, habit_id, day):
	return await conn.fetchrow(
		"select * from habit_logs where habit_id = $1 and day = $2", habit_id, day
	)


async def add_log(conn, habit_id, day, xp, coins, level_up, hp):
	"""Return False if this habit is already marked for the day."""
	added = await conn.fetchval(
		"""
		insert into habit_logs (habit_id, day, xp, coins, level_up, hp)
		values ($1, $2, $3, $4, $5, $6)
		on conflict (habit_id, day) do nothing
		returning habit_id
		""",
		habit_id,
		day,
		xp,
		coins,
		level_up,
		hp,
	)
	return added is not None


async def delete_log(conn, habit_id, day):
	await conn.execute("delete from habit_logs where habit_id = $1 and day = $2", habit_id, day)


async def move_return_hp(conn, user_id, day, hp):
	"""Hand the comeback bonus to another mark of the day. Return False if there is none."""
	moved = await conn.fetchval(
		"""
		update habit_logs set hp = $3
		where day = $2 and habit_id = (
			select l.habit_id
			from habit_logs l
			join habits h on h.id = l.habit_id
			where h.user_id = $1 and l.day = $2
			order by l.habit_id
			limit 1
		)
		returning habit_id
		""",
		user_id,
		day,
		hp,
	)
	return moved is not None


async def count_logs(conn, user_id, day):
	"""Marks on one day, archived habits included."""
	return await conn.fetchval(
		"""
		select count(*)
		from habit_logs l
		join habits h on h.id = l.habit_id
		where h.user_id = $1 and l.day = $2
		""",
		user_id,
		day,
	)


async def count_all_logs(conn, user_id):
	return await conn.fetchval(
		"""
		select count(*)
		from habit_logs l
		join habits h on h.id = l.habit_id
		where h.user_id = $1
		""",
		user_id,
	)


async def get_stats(conn, user_id, week_start, month_start):
	"""Marks of every active habit since each of the two days."""
	return await conn.fetch(
		"""
		select h.title,
			count(l.day) filter (where l.day >= $2) as week,
			count(l.day) as month
		from habits h
		left join habit_logs l on l.habit_id = h.id and l.day >= $3
		where h.user_id = $1 and h.is_active
		group by h.id
		order by h.id
		""",
		user_id,
		week_start,
		month_start,
	)
