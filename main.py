# КВЕСТ 1. Запуск (Лекция 4, слайды 20, 26, 27)
# TODO:
#   1. bot, dp, пул, create_tables
#   2. роутеры: common, habits, today, hero, shop, extra, other (other последний)
#   3. start_polling(bot, pool=pool), в finally закрыть пул
#
# КВЕСТ 6: до start_polling запустить фоновую задачу:
#   task = asyncio.create_task(day_loop(bot, pool))
#   и в finally: task.cancel()
# Подумай: почему create_task, а не await day_loop(...)?
