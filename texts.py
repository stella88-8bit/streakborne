"""Replies used in more than one place. A phrase used once stays next to its code."""

import game

NOT_AWAKENED = "You have not awakened. Send /start"
COLD_BUTTON = "This button has gone cold."
NOT_YOURS = "This oath is not yours to touch."
SOMETHING_BROKE = "The night swallowed that. Try again."
# the first lines of the two lists that carry "done" buttons
TODAY_TITLE = "Tonight's hunt:"
REMINDER_TITLE = "The candle flickers. Unfinished:"

CLASS_BONUSES = "Warrior - 20% less damage\nMage - 10% more XP\nRogue - 20% more coins"
CHOOSE_PATH = f"Choose your path:\n{CLASS_BONUSES}"
# item code -> what it does
ITEM_EFFECTS = {
	"potion": f"+{game.POTION_HP} HP, up to {game.MAX_HP}.",
	"shield": "saves you from one missed habit, by itself.",
	"scroll": "double XP until midnight.",
}
