"""One place that answers when something goes wrong in any handler."""

import logging
from contextlib import suppress

from aiogram import Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import ExceptionTypeFilter
from aiogram.types import ErrorEvent

from i18n import tr
from services.refusal import Refusal
from texts import SOMETHING_BROKE

router = Router()


async def reply(event, text, alert):
	"""Answer the message or the button that caused the error."""
	if event.update.callback_query:
		await event.update.callback_query.answer(text, show_alert=alert)
	elif event.update.message:
		await event.update.message.answer(text)


@router.errors(ExceptionTypeFilter(Refusal))
async def refused(event: ErrorEvent):
	await reply(event, event.exception.text, event.exception.alert)


# The action itself is already saved, only the reply was lost: do not ask to repeat it.
@router.errors(ExceptionTypeFilter(TelegramAPIError))
async def telegram_failed(event: ErrorEvent):
	logging.warning("Telegram refused a reply: %s", event.exception)


@router.errors()
async def broken(event: ErrorEvent):
	logging.error("a handler failed", exc_info=event.exception)
	with suppress(TelegramAPIError):
		await reply(event, tr(SOMETHING_BROKE), alert=True)
