from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   заголовок: 'Tonight\'s hunt:'
#   пусто: 'You have sworn no oaths. Add one in My habits.'
#   отметка: '+{xp} XP, +{coins} coins, streak {streak}. Well hunted.'
#   новый уровень: 'Level {level}. Your wounds close.'
#   повторно: 'This deed is already done.'
#   старая кнопка: 'This button has gone cold.'
#   Undo: 'The deed is undone.'
#   Undo нельзя: 'What is done cannot be undone.'
#   возвращение: 'The flame is low, not gone. +{hp} HP'
#
# КВЕСТ 5: Today и отметка. КВЕСТ 7: Undo.
#
# ОБРАЗЕЦ ТРАНЗАКЦИИ (новая тема):
#	async with pool.acquire() as conn:
#		async with conn.transaction():
#			habit = await ...(conn, ...)	# внутри везде conn, а не pool
#
# TODO Today: нет привычек -> 'You have sworn no oaths. Add one in My habits.'
# TODO done_<id>_<day>:
#   day не сегодня -> 'This button has gone cold.'
#   в ОДНОЙ транзакции: привычка -> reward -> add_log -> streak -> герой (add_xp)
#   add_log вернул False -> 'This deed is already done.'
#   ответ '+20 XP, +10 coins, streak 1. Well hunted.'
#   Подумай: streak для reward нужен старый или уже новый?
#   Подумай: что сделать с HP при новом уровне? А двойной опыт (double_day)?
#
# TODO возвращение (ТЗ, раздел 5): первая отметка сегодня после двух пустых дней
#   даёт +20 HP, не выше 100. Реально добавленное запиши в habit_logs.hp.
#   Подумай: что будет при HP 95?
#
# КВЕСТ 7 undo_<id>_<day>: ТЗ, раздел 5. 'What is done cannot be undone.'
#   Подумай: в каких случаях xp или coins ушли бы в минус?
