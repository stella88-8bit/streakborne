# Все кнопки (Лекция 3, слайды 36-44)
# callback_data (используй эти же в обработчиках):
#   diff_easy      arch_7      done_7_2026-12-28      undo_7_2026-12-28
#   add_habit      buy_2       use_potion
#   ready_read     ready_walk  ready_water   ready_own
from aiogram.types import (
	InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup,
)


def cancel_kb():	# образец reply-клавиатуры
	return ReplyKeyboardMarkup(
		keyboard=[[KeyboardButton(text='Cancel')]],
		resize_keyboard=True,
	)


def main_kb():
	pass	# квест 2: Today | My habits, Hero | Shop


def ready_kb():
	pass	# квест 4: три готовые привычки и Write my own


def difficulty_kb():
	pass	# квест 4


def habits_kb(habits):
	pass	# квест 4: Archive у каждой и Add habit


def today_kb(habits, day):
	pass	# квест 5: неотмеченная -> done_, отмеченная -> ✅ (квест 7: undo_)


def shop_kb(items):
	pass	# квест 7


def inventory_kb(items):
	pass	# квест 7: Use только для potion и scroll
