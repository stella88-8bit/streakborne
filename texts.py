"""Replies used in more than one place. A phrase used once stays next to its code.

The phrases here are not translated yet: pass them to tr() where they are used.
"""

import game
from i18n import N_, tr

NOT_AWAKENED = N_("You have not awakened. Send /start")
COLD_BUTTON = N_("This button has gone cold.")
NOT_YOURS = N_("This oath is not yours to touch.")
SOMETHING_BROKE = N_("The night swallowed that. Try again.")
# the first lines of the two lists that carry "done" buttons
TODAY_TITLE = N_("Tonight's hunt:")
REMINDER_TITLE = N_("The candle flickers. Unfinished:")

CLASS_BONUSES = N_("Warrior - 20% less damage\nMage - 10% more XP\nRogue - 20% more coins")
CHOOSE_PATH = N_(
	"Choose your path:\nWarrior - 20% less damage\nMage - 10% more XP\nRogue - 20% more coins"
)
# asked before the language is known, so it is written in both
CHOOSE_LANGUAGE = "Choose your language / Выбери язык"

# item code -> what it does
ITEM_EFFECTS = {
	"potion": N_("+{hp} HP, up to {max}."),
	"shield": N_("saves you from one missed habit, by itself."),
	"scroll": N_("double XP until midnight."),
}


def item_effect(code):
	effect = ITEM_EFFECTS.get(code, "")
	return tr(effect, hp=game.POTION_HP, max=game.MAX_HP) if effect else ""


# The one list of commands: both the "/" menu and /help are built from it.
# A command name itself cannot be translated: Telegram allows Latin letters only.
COMMANDS = {
	"start": N_("Awaken your hunter"),
	"about": N_("All rules and buttons"),
	"help": N_("A short guide"),
	"inventory": N_("Your belongings"),
	"stats": N_("Your chronicle"),
	"top": N_("Mightiest hunters"),
	"remind": N_("Set the daily reminder"),
	"language": N_("Choose the language"),
}

# command -> what the "/" menu and the admin panel say about it, in English only
ADMIN_COMMANDS = {
	"admin": "Admin panel",
	"players": "All players",
	"player": "One player: /player ID",
	"set": "/set level|xp|hp|coins N [ID]",
	"give": "/give potion|shield|scroll N [ID]",
	"wipe": "Erase a player: /wipe ID",
	"broadcast": "Message everyone: /broadcast TEXT",
	"remindnow": "Send me the reminder now",
}
