"""Settings from the .env file. Secrets live only there, never in the code."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
	# repr=False keeps the secrets out of logs if the object is ever printed
	bot_token: str = field(repr=False)
	database_url: str = field(repr=False)
	# Telegram IDs that may use the admin panel
	admin_ids: frozenset = field(default=frozenset(), repr=False)


def parse_ids(text):
	"""'1, 2' -> frozenset({1, 2}). Stop on a typo: a silently missing admin is confusing."""
	parts = [part.strip() for part in (text or "").split(",") if part.strip()]
	if not all(part.isdecimal() for part in parts):
		raise SystemExit("ADMIN_IDS must be Telegram IDs separated by commas")
	return frozenset(int(part) for part in parts)


def load_settings():
	load_dotenv()
	bot_token = os.getenv("BOT_TOKEN")
	database_url = os.getenv("DATABASE_URL")
	# without this check asyncpg would silently connect to the default database
	if not bot_token or not database_url:
		raise SystemExit("Set BOT_TOKEN and DATABASE_URL in .env")
	return Settings(bot_token, database_url, parse_ids(os.getenv("ADMIN_IDS")))
