"""The game clock. Days follow Dushanbe time, not the clock of the server."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

GAME_ZONE = ZoneInfo("Asia/Dushanbe")


def now():
	return datetime.now(GAME_ZONE)


def today():
	return now().date()


def yesterday():
	return today() - timedelta(days=1)
