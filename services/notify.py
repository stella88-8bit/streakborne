"""Messages the bot sends on its own, not as a reply."""

import asyncio
import logging

from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter


async def notify(bot, user_id, text):
	"""Send a message. A player who blocked the bot must not stop the others."""
	try:
		try:
			await bot.send_message(user_id, text)
		except TelegramRetryAfter as error:
			# too many messages at once: Telegram says how long to wait
			await asyncio.sleep(error.retry_after)
			await bot.send_message(user_id, text)
	except TelegramAPIError as error:
		logging.warning("could not send a message to %s: %s", user_id, type(error).__name__)
