# КВЕСТ 5. Отметки.


async def get_today(conn, user_id, day):
	# TODO: активные привычки + отметка за день (left join)
	# Подумай: условие на day в on или в where? Что изменится?
	pass


async def add_log(conn, habit_id, day, xp, coins, level_up, hp):
	# TODO: False, если отметка уже есть (on conflict do nothing + returning)
	pass


async def count_logs(conn, user_id, day):
	pass	# сколько отметок игрока за день (join с habits)


# Квест 7: получить и удалить сегодняшнюю отметку (для Undo)
