# КВЕСТ 3. Только расчёты: ни базы, ни aiogram. ТЗ, раздел 4.
# Проверка: python check_game.py
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


# Готовые образцы: даты по Душанбе.
def today():
	return datetime.now(ZoneInfo('Asia/Dushanbe')).date()


def yesterday():
	return today() - timedelta(days=1)


def reward(difficulty, streak):
	# TODO: вернуть (xp, coins). +10% опыта за каждые полные 7 дней, максимум +50%.
	# Подумай: как отбросить дробь? Растут ли от серии монеты?
	pass


def damage(difficulty):
	pass


def add_xp(level, xp, gain):
	# TODO: вернуть (level, xp, level_up). Нужно 100 * level опыта, лишнее переносится.
	# Подумай: может ли gain дать сразу два уровня? Тогда if или while?
	pass
