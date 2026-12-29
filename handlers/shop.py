"""Shop and /inventory."""

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Buy, Use
from database.shop_repo import get_inventory, get_items
from database.users_repo import get_user
from keyboards import inventory_kb, shop_kb
from services import shop

router = Router()


@router.message(StateFilter(None), F.text == "Shop")
async def show_shop(message: Message, pool):
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)
		items = await get_items(conn)
	await message.answer(
		f"The merchant waits. Your coins: {hero['coins']}", reply_markup=shop_kb(items)
	)


@router.message(StateFilter(None), Command("inventory"))
async def show_inventory(message: Message, pool):
	async with pool.acquire() as conn:
		items = await get_inventory(conn, message.from_user.id)
	if not items:
		await message.answer("Your satchel is empty.")
		return
	lines = [f"{item['title']}: {item['quantity']}" for item in items]
	await message.answer("Your belongings:\n" + "\n".join(lines), reply_markup=inventory_kb(items))


@router.callback_query(Buy.filter())
async def buy(callback: CallbackQuery, callback_data: Buy, pool):
	title = await shop.buy(pool, callback.from_user.id, callback_data.item_id)
	await callback.message.answer(f"{title} is yours.")
	await callback.answer()


@router.callback_query(Use.filter())
async def use(callback: CallbackQuery, callback_data: Use, pool):
	reply = await shop.use(pool, callback.from_user.id, callback_data.code)
	await callback.message.answer(reply)
	await callback.answer()
