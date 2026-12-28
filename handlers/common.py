from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   новый игрок: 'The night is long, stranger. What is your name, hunter?'
#   плохое имя: 'A name must be 1-30 characters. Speak again.'
#   имя принято: 'Hunter {name} has awakened.'
#   знакомый: 'Welcome back, {name}. The hunt continues.'
#   Cancel: 'The rite is abandoned.'
#   Cancel до регистрации: 'The rite is abandoned. Send /start to awaken.'
#   /help:
#   	'Keep your oaths to earn XP and coins. Break them and you bleed.'
#   	'/start - awaken'
#   	'/inventory - your belongings'
#   	'/help - this guide'
#
# КВЕСТ 2: /start, /help, Cancel, имя героя (Лекция 4, слайды 8-13)
# TODO /start: знаком -> 'Welcome back, NAME. The hunt continues.' + меню.
#   Новый -> "The night is long, stranger. What is your name, hunter?" + Cancel
# TODO Cancel (выше шагов форм): разные тексты до и после регистрации (ТЗ, раздел 7)
# TODO /help: коротко, что умеет бот
# TODO имя до 30 символов -> add_user(..., yesterday()) -> 'Hunter NAME has awakened.' + меню
# TODO квест 4: следом 'Choose your first oath:' и ready_kb()
# Подумай: почему checked_day при регистрации это вчера?
