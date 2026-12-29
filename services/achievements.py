"""Achievements. To add one, add a line to the table below."""

from typing import NamedTuple

from database.achievements_repo import add_achievement, get_codes
from database.logs_repo import count_all_logs
from i18n import N_


class Achievement(NamedTuple):
	code: str
	title: str
	stat: str
	goal: int


ACHIEVEMENTS = (
	Achievement("first_deed", N_("First deed"), "deeds", 1),
	Achievement("streak_7", N_("Streak of 7"), "streak", 7),
	Achievement("streak_30", N_("Streak of 30"), "streak", 30),
	Achievement("level_5", N_("Level 5"), "level", 5),
	Achievement("deeds_100", N_("100 deeds"), "deeds", 100),
)


async def earned(conn, user_id):
	"""Titles of the achievements a player has, in the order of the table."""
	codes = await get_codes(conn, user_id)
	return [achievement.title for achievement in ACHIEVEMENTS if achievement.code in codes]


async def award(conn, user_id, streak, level):
	"""Run inside a transaction, after a mark. Return the titles of new achievements."""
	stats = {
		"deeds": await count_all_logs(conn, user_id),
		"streak": streak,
		"level": level,
	}
	return [
		achievement.title
		for achievement in ACHIEVEMENTS
		if stats[achievement.stat] >= achievement.goal
		and await add_achievement(conn, user_id, achievement.code)
	]
