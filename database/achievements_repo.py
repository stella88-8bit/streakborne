"""Queries for the achievements table."""


async def add_achievement(conn, user_id, code):
	"""Return False if the player already has it."""
	added = await conn.fetchval(
		"""
		insert into achievements (user_id, code) values ($1, $2)
		on conflict (user_id, code) do nothing
		returning code
		""",
		user_id,
		code,
	)
	return added is not None


async def get_codes(conn, user_id):
	rows = await conn.fetch("select code from achievements where user_id = $1", user_id)
	return {row["code"] for row in rows}
