"""What an admin can do. Who is an admin is checked before this, in handlers/admin.py."""

import logging

import game
from database.admin_repo import add_items, delete_player, get_player_ids
from database.users_repo import lock_user, save_progress
from services.notify import notify
from services.refusal import Refusal

NO_PLAYER = "No such player."

MAX_LEVEL = 100
MAX_COINS = 1_000_000
STATS = ("level", "xp", "hp", "coins")


def limits_of(stat, level):
	"""The lowest and the highest value this number may have."""
	return {
		"level": (1, MAX_LEVEL),
		"xp": (0, game.xp_to_next(level) - 1),
		"hp": (1, game.MAX_HP),
		"coins": (0, MAX_COINS),
	}[stat]


async def set_stat(pool, player_id, stat, value):
	async with pool.acquire() as conn, conn.transaction():
		hero = await lock_user(conn, player_id)
		if not hero:
			raise Refusal(NO_PLAYER)
		low, high = limits_of(stat, hero["level"])
		if not low <= value <= high:
			raise Refusal(f"{stat} must be {low}-{high}.")

		numbers = {name: hero[name] for name in STATS}
		numbers[stat] = value
		# a lower level holds less XP
		numbers["xp"] = min(numbers["xp"], game.xp_to_next(numbers["level"]) - 1)
		await save_progress(conn, player_id, **numbers)


async def give(pool, player_id, code, quantity):
	async with pool.acquire() as conn, conn.transaction():
		if not await lock_user(conn, player_id):
			raise Refusal(NO_PLAYER)
		if not await add_items(conn, player_id, code, quantity):
			raise Refusal("No such item.")


async def erase(pool, player_id):
	"""Delete a player and everything they own. Return False if there was nothing."""
	async with pool.acquire() as conn, conn.transaction():
		# waits for an action of this player that is still being saved
		await lock_user(conn, player_id)
		return await delete_player(conn, player_id)


async def broadcast(bot, pool, text):
	"""Send a text to every player. Return (delivered, players)."""
	async with pool.acquire() as conn:
		players = await get_player_ids(conn)
	delivered = 0
	for player_id in players:
		delivered += await notify(bot, player_id, text)
	logging.info("broadcast delivered to %s of %s players", delivered, len(players))
	return delivered, len(players)
