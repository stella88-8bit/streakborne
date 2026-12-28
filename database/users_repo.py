# КВЕСТ 2. Герой.


async def get_user(conn, user_id):	# образец
	return await conn.fetchrow('select * from users where telegram_id = $1', user_id)


async def add_user(conn, user_id, name, checked_day):
	pass


# Квест 5: функция, которая сохраняет level, xp, hp, coins (придумай имя сам)
# Квест 6: игроки с checked_day раньше нужной даты
