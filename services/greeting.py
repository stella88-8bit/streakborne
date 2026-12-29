"""Told to every player when the bot starts again."""

import logging

from database.users_repo import get_languages
from i18n import speak, tr
from keyboards import main_kb
from services.menu import set_chat_menu
from services.notify import notify


async def greet(bot, pool, admins):
	async with pool.acquire() as conn:
		players = await get_languages(conn)

	for player in players:
		user_id = player["telegram_id"]
		# one broken player must not cost the others their greeting
		try:
			with speak(player["language"]):
				await set_chat_menu(bot, user_id, user_id in admins)
				# the keyboard comes along, so a changed or translated menu appears at once
				text = tr("The flame burns again. I am back on watch, hunter.")
				await notify(bot, user_id, text, main_kb(user_id in admins))
		except Exception:
			logging.exception("could not greet %s", user_id)
