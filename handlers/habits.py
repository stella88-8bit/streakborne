from aiogram import Router

router = Router()

# ФРАЗЫ БОТА (Streakborne). {в скобках} подставить значения.
#   список: 'Your oaths:'
#   пусто: 'You have sworn no oaths.'
#   название: 'Name your oath (up to 50 characters).'
#   плохое название: 'An oath must be 1-50 characters. Try again.'
#   сложность: 'How heavy is this oath?'
#   добавлено: 'The oath is sworn: {title}.'
#   10 активных: 'You already carry 10 oaths.'
#   3 за день: 'No more than 3 new oaths in one day.'
#   архив: 'The oath is released.'
#   чужая или архивная: 'This oath is not yours to touch.'
#   после регистрации: 'Choose your first oath:'
#   готовая добавлена: 'The oath is sworn: {title}. Already done? Mark it.'
#   повторное нажатие: 'This oath is already sworn.'
#
# КВЕСТ 4: My habits
# Готовые привычки (ТЗ, раздел 4):
# TODO словарь READY: ключ из callback_data -> (title, difficulty)
# TODO ready_<key>: проверить лимиты и повтор -> add_habit -> ответ с кнопкой done_
# TODO ready_own -> обычная форма NewHabit
# Подумай: чем обработчик ready_own отличается от остальных ready_? В каком порядке их писать?
# TODO список + кнопки Archive и Add habit
# TODO форма: title (до 50) -> difficulty (только inline-кнопка)
# TODO лимиты: не больше 10 активных и 3 новых в день
# TODO arch_<id>: не удаляем, а выключаем (is_active) и обнуляем streak.
#   Чужая или архивная -> 'This oath is not yours to touch.'
