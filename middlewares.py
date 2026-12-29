"""Code that runs before the handlers."""

from aiogram import BaseMiddleware

from clock import yesterday
from database.users_repo import get_language, get_user
from i18n import DEFAULT, language, tr
from services.days import close_user
from services.refusal import Refusal
from texts import NOT_AWAKENED


class LanguageMiddleware(BaseMiddleware):
	"""Speak the language of whoever sent the update."""

	async def __call__(self, handler, event, data):
		code = None
		user = data.get("event_from_user")
		if user:
			async with data["pool"].acquire() as conn:
				code = await get_language(conn, user.id)
		if not code:
			# not registered yet: the choice waits in the form
			code = (await data["state"].get_data()).get("language") if "state" in data else None
		language.set(code or DEFAULT)
		return await handler(event, data)


class HeroMiddleware(BaseMiddleware):
	"""Let only registered players through, with all their past days closed.

	The background job closes days once a minute. Right after midnight a player may be
	faster, and then yesterday's penalty has to come before today's actions.
	"""

	async def __call__(self, handler, event, data):
		pool = data["pool"]
		user_id = event.from_user.id
		async with pool.acquire() as conn:
			hero = await get_user(conn, user_id)
		if not hero:
			raise Refusal(tr(NOT_AWAKENED), alert=False)
		if hero["checked_day"] < yesterday():
			await close_user(data["bot"], pool, user_id)
		return await handler(event, data)
