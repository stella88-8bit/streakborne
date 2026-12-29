"""/remind 09:00 and /remind off."""

from aiogram import Router
from aiogram.filters import Command, CommandObject, StateFilter
from aiogram.types import Message

from handlers.helpers import parse_time
from services.reminders import schedule_reminder

router = Router()


@router.message(StateFilter(None), Command("remind"))
async def set_reminder(message: Message, command: CommandObject, pool):
	argument = (command.args or "").strip().lower()
	if argument == "off":
		await schedule_reminder(pool, message.from_user.id, None)
		await message.answer("I will stay silent.")
		return

	remind_at = parse_time(argument)
	if remind_at is None:
		await message.answer("Use /remind 09:00 or /remind off.")
		return
	await schedule_reminder(pool, message.from_user.id, remind_at)
	await message.answer(f"I will call you at {remind_at:%H:%M}.")
