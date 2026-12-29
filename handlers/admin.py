"""The admin panel: for the Telegram IDs listed in ADMIN_IDS, invisible to everyone else.

The check sits on the router, so it covers messages and buttons alike: button data can be
forged, and a hidden command is not a protected command. Every change is written to the log.
"""

import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from callbacks import Admin, Wipe
from clock import today
from database.admin_repo import get_player_ids, get_players, get_totals
from database.habits_repo import get_habits
from database.shop_repo import get_inventory
from database.users_repo import get_user
from handlers.helpers import redraw
from keyboards import admin_kb, confirm_kb
from services import admin
from services.refusal import Refusal
from services.reminders import remind
from texts import COLD_BUTTON

router = Router()


def is_admin(event, admins):
	return event.from_user.id in admins


router.message.filter(is_admin)
router.callback_query.filter(is_admin)

# command -> what the "/" menu and the panel say about it
ADMIN_COMMANDS = {
	"admin": "Admin panel",
	"players": "All players",
	"player": "One player: /player ID",
	"set": "/set level|xp|hp|coins N [ID]",
	"give": "/give potion|shield|scroll N [ID]",
	"wipe": "Erase a player: /wipe ID",
	"broadcast": "Message everyone: /broadcast TEXT",
	"remindnow": "Send me the reminder now",
}

ADMIN_HELP = "\n".join(
	[
		*(f"/{command} - {description}" for command, description in ADMIN_COMMANDS.items()),
		"",
		"[ID] is a player's Telegram ID. Without it the command changes your own hero.",
	]
)

MAX_PLAYERS_SHOWN = 50
MAX_GIVEN = 99
MAX_BROADCAST = 1000


def parse_number(text):
	"""'15' -> 15. None for anything else, negative numbers included."""
	return int(text) if text.isdecimal() and len(text) <= 18 else None


def target(words, position, own_id):
	"""The player named in words[position], or the admin if the command names nobody."""
	if len(words) <= position:
		return own_id
	return parse_number(words[position])


async def panel_text(pool):
	async with pool.acquire() as conn:
		totals = await get_totals(conn, today())
	return (
		"Admin panel\n"
		f"Players: {totals['players']}\n"
		f"Active habits: {totals['habits']}\n"
		f"Marks today: {totals['marks']}"
	)


async def players_text(pool):
	async with pool.acquire() as conn:
		total = (await get_totals(conn, today()))["players"]
		players = await get_players(conn, MAX_PLAYERS_SHOWN)
	if not players:
		return "There are no players yet."
	lines = [
		f"{p['telegram_id']} - {p['name']}, level {p['level']}, {p['coins']} coins" for p in players
	]
	if total > len(players):
		lines.append(f"...and {total - len(players)} more.")
	return "\n".join(lines)


async def player_card(pool, player_id):
	async with pool.acquire() as conn:
		hero = await get_user(conn, player_id)
		if not hero:
			raise Refusal(admin.NO_PLAYER)
		habits = await get_habits(conn, player_id)
		items = await get_inventory(conn, player_id)
	remind_at = f"{hero['remind_at']:%H:%M}" if hero["remind_at"] else "off"
	return "\n".join(
		[
			f"{hero['name']} ({player_id})",
			f"{hero['hero_class']}, level {hero['level']}",
			f"XP {hero['xp']}, HP {hero['hp']}, coins {hero['coins']}",
			f"Reminder: {remind_at}",
			"",
			*(f"{h['title']} ({h['difficulty']}), streak {h['streak']}" for h in habits),
			*(f"{item['title']}: {item['quantity']}" for item in items),
		]
	)


async def ask_to_erase(message, pool, player_id, own_id):
	async with pool.acquire() as conn:
		hero = await get_user(conn, player_id)
	if not hero:
		raise Refusal(admin.NO_PLAYER)
	who = "your hero" if player_id == own_id else f"{hero['name']} ({player_id})"
	await message.answer(
		f"Erase {who} with all habits, marks, items and achievements? This cannot be undone.",
		reply_markup=confirm_kb("Yes, erase", Wipe(player_id=player_id)),
	)


@router.message(Command("admin"))
@router.message(F.text == "Admin")
async def show_panel(message: Message, pool):
	await message.answer(await panel_text(pool), reply_markup=admin_kb("panel"))


@router.message(Command("players"))
async def show_players(message: Message, pool):
	await message.answer(await players_text(pool))


@router.message(Command("player"))
async def show_player(message: Message, command: CommandObject, pool):
	player_id = target((command.args or "").split(), 0, message.from_user.id)
	if player_id is None:
		raise Refusal("Use /player ID.")
	await message.answer(await player_card(pool, player_id))


@router.message(Command("set"))
async def set_stat(message: Message, command: CommandObject, pool):
	words = (command.args or "").lower().split()
	valid = len(words) in (2, 3) and words[0] in admin.STATS
	value = parse_number(words[1]) if valid else None
	player_id = target(words, 2, message.from_user.id) if valid else None
	if value is None or player_id is None:
		raise Refusal("Use /set level|xp|hp|coins N [ID].")

	await admin.set_stat(pool, player_id, words[0], value)
	logging.info("admin %s set %s=%s for %s", message.from_user.id, words[0], value, player_id)
	await message.answer(f"Done: {words[0]} is {value}.")


@router.message(Command("give"))
async def give(message: Message, command: CommandObject, pool):
	words = (command.args or "").lower().split()
	valid = len(words) in (2, 3)
	quantity = parse_number(words[1]) if valid else None
	player_id = target(words, 2, message.from_user.id) if valid else None
	if quantity is None or not 1 <= quantity <= MAX_GIVEN or player_id is None:
		raise Refusal(f"Use /give potion|shield|scroll N [ID], N is 1-{MAX_GIVEN}.")

	await admin.give(pool, player_id, words[0], quantity)
	logging.info("admin %s gave %s %s to %s", message.from_user.id, quantity, words[0], player_id)
	await message.answer(f"Done: {words[0]} +{quantity}.")


@router.message(Command("remindnow"))
async def remind_now(message: Message, pool):
	if not await remind(message.bot, pool, message.from_user.id, today()):
		await message.answer("Nothing is unfinished.")


@router.message(F.text == "Reset me")
async def reset_me(message: Message, state: FSMContext, pool):
	await state.clear()
	await ask_to_erase(message, pool, message.from_user.id, message.from_user.id)


@router.message(Command("wipe"))
async def wipe(message: Message, command: CommandObject, pool):
	# no default here: a bare /wipe must never mean "me"
	player_id = parse_number((command.args or "").strip())
	if player_id is None:
		raise Refusal("Use /wipe ID.")
	await ask_to_erase(message, pool, player_id, message.from_user.id)


@router.callback_query(Wipe.filter())
async def erase(callback: CallbackQuery, callback_data: Wipe, state: FSMContext, pool):
	player_id = callback_data.player_id
	if not await admin.erase(pool, player_id):
		raise Refusal("There is nothing to erase.")
	logging.info("admin %s erased player %s", callback.from_user.id, player_id)

	await redraw(callback, None, f"Player {player_id} is erased.")
	if player_id == callback.from_user.id:
		await state.clear()
		await callback.message.answer(
			"Your hero is erased. Send /start to awaken again.",
			reply_markup=ReplyKeyboardRemove(),
		)
	await callback.answer()


@router.message(Command("broadcast"))
async def ask_to_broadcast(message: Message, command: CommandObject, pool):
	text = (command.args or "").strip()
	if not 1 <= len(text) <= MAX_BROADCAST:
		raise Refusal(f"Use /broadcast TEXT, up to {MAX_BROADCAST} characters.")
	async with pool.acquire() as conn:
		players = await get_player_ids(conn)
	# the preview holds the text itself: what the admin reads is what will be sent
	await message.answer(
		f"Send this to {len(players)} players?\n\n{text}",
		reply_markup=confirm_kb("Yes, send", Admin(action="broadcast")),
	)


@router.callback_query(Admin.filter(F.action == "broadcast"))
async def send_broadcast(callback: CallbackQuery, pool):
	if not isinstance(callback.message, Message):
		raise Refusal(COLD_BUTTON, alert=False)
	text = callback.message.text.partition("\n\n")[2]
	if not text:
		raise Refusal(COLD_BUTTON, alert=False)
	# Telegram rejects the second removal of the buttons, so two taps cannot send twice
	try:
		await callback.message.edit_reply_markup(reply_markup=None)
	except TelegramBadRequest as error:
		raise Refusal("Already sent.", alert=False) from error

	await callback.answer()
	delivered, players = await admin.broadcast(callback.bot, pool, text)
	await callback.message.answer(f"Sent to {delivered} of {players}.")


@router.callback_query(Admin.filter(F.action == "reset"))
async def reset_from_panel(callback: CallbackQuery, pool):
	await ask_to_erase(callback.message, pool, callback.from_user.id, callback.from_user.id)
	await callback.answer()


@router.callback_query(Admin.filter(F.action == "cancel"))
async def cancel(callback: CallbackQuery):
	await redraw(callback, None, "Nothing was changed.")
	await callback.answer()


@router.callback_query(Admin.filter())
async def show_page(callback: CallbackQuery, callback_data: Admin, pool):
	if callback_data.action == "players":
		text = await players_text(pool)
	elif callback_data.action == "help":
		text = ADMIN_HELP
	else:
		text = await panel_text(pool)
	await redraw(callback, admin_kb(callback_data.action), text)
	await callback.answer()
