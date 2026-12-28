from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   магазин: 'The merchant waits. Your coins: {coins}'
#   покупка: '{title} is yours.'
#   мало монет: 'Not enough coins, hunter.'
#   инвентарь: 'Your belongings:'
#   пустой инвентарь: 'Your satchel is empty.'
#   зелье: 'Warmth returns. HP: {hp}/100'
#   свиток: 'Tonight, XP is doubled.'
#   предмета нет: 'You do not have that.'
#
# КВЕСТ 7: Shop, /inventory
# TODO buy_<id>: не хватило -> всплывающий 'Not enough coins, hunter.'
# TODO use_potion: +30 HP, не выше 100. use_scroll: double_day = сегодня.
#   shield руками не используется.
