from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   '{name}, level {level}'
#   'XP: {xp}/{need}'
#   'HP: {hp}/100'
#   'Coins: {coins}'
#   'Best streak: {best}'
#
# КВЕСТ 5: Hero
# TODO: имя, уровень, XP 40/100, HP 85/100, монеты, Best streak
# Подумай: best_streak обновляется при закрытии дня. А если текущая серия уже больше?
