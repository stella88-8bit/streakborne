# КВЕСТ 6. Закрытие дня. ТЗ, разделы 5 и 8. Самая новая тема.
# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   отчёт: 'Dawn. Yesterday: {done} of {total}, -{damage} HP'
#   сработал щит: 'Your shield took the blow.'
#   смерть: 'Your flame has gone out. Rise again, hunter.'
import asyncio
import logging


# Образец фоновой задачи: ошибка не должна убить цикл.
async def day_loop(bot, pool):
	while True:
		try:
			await close_days(bot, pool)
		except Exception:
			logging.exception('close_days failed')
		await asyncio.sleep(60)


async def close_days(bot, pool):
	# TODO: все игроки, у кого checked_day раньше вчера -> close_user для каждого
	pass


async def close_user(bot, pool, user_id):
	# TODO: пока checked_day < вчера: день d = checked_day + 1.
	#   Сонный день (нет отметок за d и d - 1, а за d - 1 были пропуски):
	#     без урона, щитов и отчёта, серии 0.
	#   Одна транзакция на один день (образец в handlers/today.py):
	#     пропущенные привычки -> щит или урон и серия 0
	#     best_streak, новый checked_day
	#     HP 0: xp = 0, coins // 2, HP 100, уровень остаётся, 'Your flame has gone out. Rise again, hunter.'
	#   После транзакции: отчёт 'Dawn. Yesterday: 1 of 2, -15 HP'.
	#   Игрок заблокировал бота -> поймать TelegramAPIError.
	# Подумай: что если игрок нажмёт отметку в 00:00, пока вчера ещё не закрыто?
	#   Откуда ещё стоит вызвать close_user?
	pass
