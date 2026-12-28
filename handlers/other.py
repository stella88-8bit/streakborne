from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   не зарегистрирован: 'You have not awakened. Send /start'
#   идёт форма: 'Answer the question above or press Cancel.'
#   неизвестная кнопка: 'This button has gone cold.'
#
# КВЕСТ 2. Всегда последний. ТЗ, раздел 7.
# TODO сообщение: незарегистрирован -> 'You have not awakened. Send /start';
#   идёт форма -> 'Answer the question above or press Cancel.'
# TODO любая необработанная inline-кнопка -> 'This button has gone cold.'
