"""Two languages. The English phrase in the code is the key, ru.py holds the Russian one.

tr("Hunter {name} has awakened.", name=name) speaks the language of the current player.
N_("...") only marks a phrase that is translated later, when the player is known.
"""

from contextlib import contextmanager
from contextvars import ContextVar

from ru import RU

# code -> what the language calls itself
LANGUAGES = {"en": "English", "ru": "Русский"}
DEFAULT = "en"

# every update and every background task sees its own value
language = ContextVar("language", default=DEFAULT)


def tr(text, **values):
	translated = RU[text] if language.get() == "ru" and text in RU else text
	return translated.format(**values) if values else translated


def N_(text):
	return text


def variants(text):
	"""The phrase in every language: for buttons and values that come back from a chat."""
	return (text, RU.get(text, text))


@contextmanager
def speak(code):
	"""Speak to another player for a while: reminders, reports, greetings."""
	token = language.set(code)
	try:
		yield
	finally:
		language.reset(token)
