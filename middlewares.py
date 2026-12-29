"""Code that runs before the handlers."""

from aiogram import BaseMiddleware

from clock import yesterday
from database.users_repo import get_user
from services.days import close_user
from services.refusal import Refusal
from texts import NOT_AWAKENED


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
			raise Refusal(NOT_AWAKENED, alert=False)
		if hero["checked_day"] < yesterday():
			await close_user(data["bot"], pool, user_id)
		return await handler(event, data)
