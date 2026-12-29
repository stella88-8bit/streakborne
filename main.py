"""Entry point: connects the parts and starts the bot. Run: python main.py"""

import asyncio
import logging
from contextlib import suppress

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatType
from aiogram.types import BotCommandScopeAllPrivateChats

from config import load_settings
from database.db import create_tables, get_pool
from handlers import build_router
from middlewares import LanguageMiddleware

# from services.greeting import greet
from services.menu import set_chat_menu, set_menu
from services.scheduler import run_forever
from texts import COMMANDS

# more updates than this wait their turn, so a flood of messages cannot exhaust the memory
MAX_PARALLEL_UPDATES = 50


def create_bot(token, session=None):
	# a hero can be named like a link: without this, /top would show a preview of it to everyone
	return Bot(token, session, default=DefaultBotProperties(link_preview_is_disabled=True))


def create_dispatcher(admins=frozenset()):
	dp = Dispatcher()
	# like "pool", handlers and filters get it through a parameter with this name
	dp["admins"] = admins
	# before everything else, so that every answer is in the language of the player
	dp.update.outer_middleware(LanguageMiddleware())
	# A hero belongs to one person. In a group the bot would answer every message,
	# and all anonymous admins would share one hero.
	dp.message.filter(F.chat.type == ChatType.PRIVATE)
	dp.callback_query.filter(F.message.chat.type == ChatType.PRIVATE)
	dp.include_router(build_router())
	return dp


async def publish_commands(bot, admins=frozenset()):
	"""Fill the menu that Telegram opens on "/", so players can find every command."""
	await set_menu(bot, COMMANDS, BotCommandScopeAllPrivateChats())
	# an admin's own chat gets a longer menu, nobody else sees these commands
	for admin_id in admins:
		await set_chat_menu(bot, admin_id, admin=True)


async def main():
	settings = load_settings()
	bot = create_bot(settings.bot_token)
	dp = create_dispatcher(settings.admin_ids)

	async with await get_pool(settings.database_url) as pool:
		async with pool.acquire() as conn:
			await create_tables(conn)
		await publish_commands(bot, settings.admin_ids)
		# a task runs next to polling; awaiting the endless loop here would block the bot
		background = [
			asyncio.create_task(run_forever(bot, pool)),
			# the "I am back" message is switched off: restore this line and the import above
			# asyncio.create_task(greet(bot, pool, settings.admin_ids)),
		]
		try:
			# aiogram passes "pool" to every handler that has a parameter with this name
			await dp.start_polling(bot, pool=pool, tasks_concurrency_limit=MAX_PARALLEL_UPDATES)
		finally:
			for task in background:
				task.cancel()
			# wait for them to give their connections back before the pool closes
			for task in background:
				with suppress(asyncio.CancelledError):
					await task


if __name__ == "__main__":
	logging.basicConfig(level=logging.INFO)
	asyncio.run(main())
