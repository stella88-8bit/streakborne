"""Telegram commands and buttons, one file per screen."""

from aiogram import Router

from handlers import about, admin, common, errors, habits, hero, other, remind, shop, stats, today
from middlewares import HeroMiddleware


def build_router():
	"""Put the routers together. aiogram asks them in this order, and the first match wins."""
	players = Router(name="players")
	players.message.middleware(HeroMiddleware())
	players.callback_query.middleware(HeroMiddleware())
	players.include_routers(
		habits.router,
		today.router,
		hero.router,
		shop.router,
		stats.router,
		remind.router,
	)

	root = Router(name="root")
	# "other" catches everything left over, so it has to be last
	root.include_routers(
		errors.router,
		# before the forms, so its buttons are never read as a name or a title
		admin.router,
		about.router,
		common.router,
		players,
		other.router,
	)
	return root
