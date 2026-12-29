"""The menu that Telegram opens on "/"."""

import logging

from aiogram.exceptions import TelegramAPIError
from aiogram.types import BotCommand, BotCommandScopeChat

from i18n import tr
from texts import ADMIN_COMMANDS, COMMANDS


async def set_menu(bot, commands, scope):
	menu = [BotCommand(command=name, description=tr(text)) for name, text in commands.items()]
	try:
		await bot.set_my_commands(menu, scope=scope)
	except TelegramAPIError as error:
		# the game works without the menu, so it must not stop anything
		logging.warning("could not set the command menu: %s", type(error).__name__)


async def set_chat_menu(bot, chat_id, admin):
	"""One player's own menu, in the current language. An admin's is longer."""
	commands = COMMANDS | ADMIN_COMMANDS if admin else COMMANDS
	await set_menu(bot, commands, BotCommandScopeChat(chat_id=chat_id))
