"""Buying and using items."""

import game
from clock import today
from database.shop_repo import buy_item, count_item, get_item, use_item
from database.users_repo import lock_user, set_double_day, set_hp
from i18n import tr
from services.refusal import Refusal
from texts import COLD_BUTTON, NOT_AWAKENED


async def buy(pool, user_id, item_id, owned):
	"""Buy one item, if the player still has as many as the button shows. Return it."""
	async with pool.acquire() as conn, conn.transaction():
		# the count is read under the lock, so of several quick taps only one still matches
		if not await lock_user(conn, user_id):
			raise Refusal(tr(NOT_AWAKENED))
		item = await get_item(conn, item_id)
		if not item:
			raise Refusal(tr(COLD_BUTTON), alert=False)
		if await count_item(conn, user_id, item_id) != owned:
			raise Refusal(tr("The shelf has changed. Tap again to buy."), alert=False)
		if not await buy_item(conn, user_id, item_id):
			raise Refusal(tr("Not enough coins, hunter."))
	return item


async def drink_potion(conn, hero):
	if hero["hp"] >= game.MAX_HP:
		raise Refusal(tr("You have no wounds to close."))
	hp = game.heal(hero["hp"], game.POTION_HP)
	await set_hp(conn, hero["telegram_id"], hp)
	return tr("Warmth returns. HP: {hp}/{max}", hp=hp, max=game.MAX_HP)


async def read_scroll(conn, hero):
	day = today()
	if hero["double_day"] == day:
		raise Refusal(tr("XP is already doubled tonight."))
	await set_double_day(conn, hero["telegram_id"], day)
	return tr("Tonight, XP is doubled.")


# Item code -> what it does. A shield is not here: it is spent by itself when a day is closed.
EFFECTS = {"potion": drink_potion, "scroll": read_scroll}


async def use(pool, user_id, code):
	"""Spend an item and apply its effect. Return the reply for the player."""
	async with pool.acquire() as conn, conn.transaction():
		hero = await lock_user(conn, user_id)
		if not hero:
			raise Refusal(tr(NOT_AWAKENED))
		if not await use_item(conn, user_id, code):
			raise Refusal(tr("You do not have that."))
		# a refusal here cancels the transaction, so a useless item is not spent
		return await EFFECTS[code](conn, hero)
