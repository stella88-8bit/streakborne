"""Entry point: connects the parts and starts the bot. Run: python main.py"""

import asyncio
import logging
from contextlib import suppress

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BotCommand, BotCommandScopeAllPrivateChats, BotCommandScopeChat

from config import load_settings
from database.db import create_tables, get_pool
from handlers import build_router
from handlers.admin import ADMIN_COMMANDS
from handlers.common import COMMANDS
from services.scheduler import run_forever

# more updates than this wait their turn, so a flood of messages cannot exhaust the memory
MAX_PARALLEL_UPDATES = 50


def create_bot(token, session=None):
	# a hero can be named like a link: without this, /top would show a preview of it to everyone
	return Bot(token, session, default=DefaultBotProperties(link_preview_is_disabled=True))


def create_dispatcher(admins=frozenset()):
	dp = Dispatcher()
	# like "pool", handlers and filters get it through a parameter with this name
	dp["admins"] = admins
	# A hero belongs to one person. In a group the bot would answer every message,
	# and all anonymous admins would share one hero.
	dp.message.filter(F.chat.type == ChatType.PRIVATE)
	dp.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)
	dp.include_router(build_router())
	return dp


async def set_menu(bot, commands, scope):
	menu = [BotCommand(command=name, description=text) for name, text in commands.items()]
	try:
		await bot.set_my_commands(menu, scope=scope)
	except TelegramAPIError as error:
		# the game works without the menu, so it must not stop the start
		logging.warning("could not set the command menu: %s", type(error).__name__)


async def publish_commands(bot, admins=frozenset()):
	"""Fill the menu that Telegram opens on "/", so players can find every command."""
	await set_menu(bot, COMMANDS, BotCommandScopeAllPrivateChats())
	# an admin's own chat gets a longer menu, nobody else sees these commands
	for admin_id in admins:
		await set_menu(bot, COMMANDS | ADMIN_COMMANDS, BotCommandScopeChat(chat_id=admin_id))


async def main():
	settings = load_settings()
	bot = create_bot(settings.bot_token)
	dp = create_dispatcher(settings.admin_ids)

	async with await get_pool(settings.database_url) as pool:
		async with pool.acquire() as conn:
			await create_tables(conn)
		await publish_commands(bot, settings.admin_ids)
		# a task runs next to polling; awaiting the endless loop here would block the bot
		background = asyncio.create_task(run_forever(bot, pool))
		try:
			# aiogram passes "pool" to every handler that has a parameter with this name
			await dp.start_polling(bot, pool=pool, tasks_concurrency_limit=MAX_PARALLEL_UPDATES)
		finally:
			background.cancel()
			# wait for it to give its connection back before the pool closes
			with suppress(asyncio.CancelledError):
				await background


if __name__ == "__main__":
	logging.basicConfig(level=logging.INFO)
	asyncio.run(main())
