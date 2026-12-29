"""Messages the bot sends on its own, not as a reply."""

import asyncio
import logging

from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter


async def notify(bot, user_id, text, keyboard=None):
	"""Send a message and say if it arrived. A blocked bot must not stop the other players."""
	try:
		try:
			await bot.send_message(user_id, text, reply_markup=keyboard)
		except TelegramRetryAfter as error:
			# too many messages at once: Telegram says how long to wait
			await asyncio.sleep(error.retry_after)
			await bot.send_message(user_id, text, reply_markup=keyboard)
	except TelegramAPIError as error:
		logging.warning("could not send a message to %s: %s", user_id, type(error).__name__)
		return False
	return True
