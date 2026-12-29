"""Small helpers for the handlers."""

import unicodedata
from contextlib import suppress
from datetime import time

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message

# Invisible, but needed: they join letters in some alphabets and build emoji like 👨‍👩‍👧.
JOINERS = "\u200c\u200d"


def clean_line(text):
	"""Turn player input into one safe visible line.

	Names are shown to other players in /top. A line break could fake a second row there,
	and hidden characters could make a name empty or flip the text around it.
	"""
	# "Cc" are control characters, "Cf" are invisible formatting ones
	visible = [
		char
		for char in text
		if char in JOINERS or char.isspace() or unicodedata.category(char) not in ("Cc", "Cf")
	]
	line = " ".join("".join(visible).split())
	return line if line.strip(JOINERS + " ") else ""


def parse_time(text):
	"""'09:00' -> time(9, 0). None if the format is wrong."""
	hours, _, minutes = text.partition(":")
	if len(minutes) != 2 or len(hours) not in (1, 2) or not (hours + minutes).isdecimal():
		return None
	if int(hours) > 23 or int(minutes) > 59:
		return None
	return time(int(hours), int(minutes))


async def redraw(callback, keyboard, text=None):
	"""Update the message under the button. It is only decoration, so a failure is ignored."""
	# a message older than 48 hours arrives without its content and cannot be edited
	if not isinstance(callback.message, Message):
		return
	# after two quick taps the message may already look the way we want
	with suppress(TelegramBadRequest):
		if text is None:
			await callback.message.edit_reply_markup(reply_markup=keyboard)
		else:
			await callback.message.edit_text(text, reply_markup=keyboard)
