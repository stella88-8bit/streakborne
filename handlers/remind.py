"""The reminder screen, /remind 09:00 and /remind off."""

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Open, Remind
from database.users_repo import get_user
from handlers.helpers import parse_time, redraw
from i18n import tr
from keyboards import reminder_kb
from services.reminders import schedule_reminder

router = Router()


async def reminder_screen(pool, user_id):
	"""Return (text, keyboard)."""
	async with pool.acquire() as conn:
		hero = await get_user(conn, user_id)
	current = f"{hero['remind_at']:%H:%M}" if hero["remind_at"] else "off"
	shown = current if hero["remind_at"] else tr("off")
	text = tr("Daily call: {time}.\nAnother time: /remind 07:30", time=shown)
	return text, reminder_kb(current)


async def change_reminder(pool, user_id, argument):
	"""Apply "09:00" or "off". Return the reply, or None if it is neither."""
	if argument == "off":
		await schedule_reminder(pool, user_id, None)
		return tr("I will stay silent.")
	remind_at = parse_time(argument)
	if remind_at is None:
		return None
	await schedule_reminder(pool, user_id, remind_at)
	return tr("I will call you at {time}.", time=f"{remind_at:%H:%M}")


@router.message(StateFilter(None), Command("remind"))
async def set_reminder(message: Message, command: CommandObject, pool):
	argument = (command.args or "").strip().lower()
	if not argument:
		text, keyboard = await reminder_screen(pool, message.from_user.id)
		await message.answer(text, reply_markup=keyboard)
		return

	reply = await change_reminder(pool, message.from_user.id, argument)
	await message.answer(reply or tr("Use /remind 09:00 or /remind off."))


@router.callback_query(Open.filter(F.page == "reminder"))
async def open_reminder(callback: CallbackQuery, pool):
	text, keyboard = await reminder_screen(pool, callback.from_user.id)
	await callback.message.answer(text, reply_markup=keyboard)
	await callback.answer()


@router.callback_query(Remind.filter())
async def pick_time(callback: CallbackQuery, callback_data: Remind, pool):
	reply = await change_reminder(pool, callback.from_user.id, callback_data.at)
	text, keyboard = await reminder_screen(pool, callback.from_user.id)
	await redraw(callback, keyboard, text)
	await callback.answer(reply)
