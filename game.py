"""The rules of the game.

Pure functions only: no database, no Telegram and no clock. The same input always gives
the same output, so every rule can be read and tested on its own.
"""

from typing import NamedTuple


class Rule(NamedTuple):
	xp: int
	coins: int
	damage: int


RULES = {
	"easy": Rule(xp=10, coins=5, damage=5),
	"medium": Rule(xp=20, coins=10, damage=10),
	"hard": Rule(xp=35, coins=15, damage=15),
}


class Limits(NamedTuple):
	active: int
	new_per_day: int


# what a new hero may carry, and how often both limits grow by one
BASE_LIMITS = Limits(active=30, new_per_day=9)
LEVELS_PER_SLOT = 3

HERO_CLASSES = ("Warrior", "Mage", "Rogue")

MAX_HP = 100
POTION_HP = 30
# HP for coming back after two empty days
RETURN_HP = 20


def xp_to_next(level):
	return 100 * level


def habit_limits(level):
	"""One more oath of each kind at levels 3, 6, 9 and so on."""
	bonus = level // LEVELS_PER_SLOT
	return Limits(BASE_LIMITS.active + bonus, BASE_LIMITS.new_per_day + bonus)


def reward(difficulty, streak, hero_class=None):
	"""Return (xp, coins) for one mark. The streak already includes this mark."""
	rule = RULES[difficulty]
	# +10% XP per full 7 days, up to +50%; coins do not grow with the streak
	streak_percent = 100 + min(streak // 7 * 10, 50)
	mage_percent = 110 if hero_class == "Mage" else 100
	rogue_percent = 120 if hero_class == "Rogue" else 100
	# one integer division, so the fraction is dropped only once
	xp = rule.xp * streak_percent * mage_percent // 10000
	coins = rule.coins * rogue_percent // 100
	return xp, coins


def damage(difficulty, hero_class=None):
	"""HP lost for one missed habit."""
	warrior_percent = 80 if hero_class == "Warrior" else 100
	return RULES[difficulty].damage * warrior_percent // 100


def add_xp(level, xp, gain):
	"""Return (level, xp, level_up). Extra XP is carried over to the next level."""
	new_level = level
	xp += gain
	# a loop, because one large gain can cross two levels
	while xp >= xp_to_next(new_level):
		xp -= xp_to_next(new_level)
		new_level += 1
	return new_level, xp, new_level > level


def heal(hp, amount):
	return min(hp + amount, MAX_HP)


def take_damage(hp, xp, coins, lost):
	"""Return (hp, xp, coins, died). Death costs all XP and half the coins, not the level."""
	if hp > lost:
		return hp - lost, xp, coins, False
	return MAX_HP, 0, coins // 2, True


def can_undo(hero, log):
	"""A new level cannot be taken back, and spent coins cannot be returned."""
	return not log["level_up"] and hero["coins"] >= log["coins"] and hero["xp"] >= log["xp"]
