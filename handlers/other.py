"""Catch-all for everything the other handlers did not take. It must be included last."""

from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from database.users_repo import get_user
from i18n import tr
from texts import COLD_BUTTON, NOT_AWAKENED

router = Router()


@router.message()
async def unknown_message(message: Message, state: FSMContext, pool):
	# form first: a new player filling in the name is not registered yet
	if await state.get_state():
		await message.answer(tr("Answer the question above or press Cancel."))
		return

	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)
	if not hero:
		await message.answer(tr(NOT_AWAKENED))


@router.callback_query()
async def unknown_button(callback: CallbackQuery):
	await callback.answer(tr(COLD_BUTTON))
