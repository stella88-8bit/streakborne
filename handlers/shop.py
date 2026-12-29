"""Shop and /inventory."""

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.types import CallbackQuery, Message

from callbacks import Buy, Open, Use
from database.shop_repo import get_inventory, get_shelf
from database.users_repo import get_user
from handlers.helpers import redraw
from i18n import N_, tr
from keyboards import SHOP, USABLE, bought_kb, inventory_kb, shop_kb
from services import shop
from services.refusal import Refusal
from texts import item_effect

router = Router()

# the titles in database/seed.sql, listed so that they can be translated
ITEM_TITLES = (N_("Potion"), N_("Shield"), N_("Scroll"))


@router.message(StateFilter(None), F.text.in_(SHOP))
async def show_shop(message: Message, pool):
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)
		items = await get_shelf(conn, message.from_user.id)
	lines = [f"{tr(item['title'])}: {item_effect(item['code'])}" for item in items]
	greeting = tr("The merchant waits. Your coins: {coins}", coins=hero["coins"])
	await message.answer(
		"\n".join([greeting, "", *lines]),
		reply_markup=shop_kb(items),
	)


async def inventory_screen(pool, user_id):
	"""Return (text, keyboard)."""
	async with pool.acquire() as conn:
		items = await get_inventory(conn, user_id)
	if not items:
		return tr("Your satchel is empty."), None
	lines = [f"{tr(item['title'])}: {item['quantity']}" for item in items]
	return "\n".join([tr("Your belongings:"), *lines]), inventory_kb(items)


@router.message(StateFilter(None), Command("inventory"))
async def show_inventory(message: Message, pool):
	text, keyboard = await inventory_screen(pool, message.from_user.id)
	await message.answer(text, reply_markup=keyboard)


@router.callback_query(Open.filter(F.page == "inventory"))
async def open_inventory(callback: CallbackQuery, pool):
	text, keyboard = await inventory_screen(pool, callback.from_user.id)
	await callback.message.answer(text, reply_markup=keyboard)
	await callback.answer()


async def redraw_shelf(callback, pool):
	"""New buttons under the shop message: the old ones no longer match the satchel."""
	async with pool.acquire() as conn:
		items = await get_shelf(conn, callback.from_user.id)
	await redraw(callback, shop_kb(items))


@router.callback_query(Buy.filter())
async def buy(callback: CallbackQuery, callback_data: Buy, pool):
	try:
		item = await shop.buy(
			pool, callback.from_user.id, callback_data.item_id, callback_data.owned
		)
	except Refusal:
		await redraw_shelf(callback, pool)
		raise
	await redraw_shelf(callback, pool)
	text = tr("{item} is yours.", item=tr(item["title"]))
	if item["code"] not in USABLE:
		text += " " + tr("It works by itself.")
	await callback.message.answer(text, reply_markup=bought_kb(item["code"]))
	await callback.answer()


@router.callback_query(Use.filter())
async def use(callback: CallbackQuery, callback_data: Use, pool):
	reply = await shop.use(pool, callback.from_user.id, callback_data.code)
	await callback.message.answer(reply)
	await callback.answer()
