import unittest
from datetime import date, time

from callbacks import Archive, Done, Use
from handlers.helpers import clean_line, parse_time


class CleanLineTest(unittest.TestCase):
	def test_becomes_one_line(self):
		self.assertEqual(clean_line("  Bo \n 1.  King "), "Bo 1. King")

	def test_hidden_characters_are_removed(self):
		# zero width space, word joiner, right-to-left override, NUL
		self.assertEqual(clean_line("\u200b\u2060"), "")
		self.assertEqual(clean_line("a\u202eb\x00c"), "abc")

	def test_only_joiners_is_empty(self):
		self.assertEqual(clean_line("\u200d \u200c"), "")

	def test_real_text_stays(self):
		for text in ("Ғафур", "می‌خواهم", "👨‍👩‍👧 family"):
			self.assertEqual(clean_line(text), text)


class ParseTimeTest(unittest.TestCase):
	def test_good(self):
		self.assertEqual(parse_time("09:05"), time(9, 5))
		self.assertEqual(parse_time("9:05"), time(9, 5))

	def test_bad(self):
		for text in ("", "9", "24:00", "09:60", "ab:cd", "09:5", "-1:00", "09:00:00"):
			self.assertIsNone(parse_time(text), text)


class CallbackTest(unittest.TestCase):
	def test_format(self):
		data = Done(habit_id=7, day=date(2026, 12, 28))
		self.assertEqual(data.pack(), "done_7_2026-12-28")
		self.assertEqual(Done.unpack("done_7_2026-12-28"), data)

	def test_forged_data_is_rejected(self):
		bad = (
			(Archive, "arch_0"),
			(Archive, "arch_-1"),
			(Archive, "arch_99999999999"),
			(Archive, "arch_1_2"),
			(Done, "done_1_yesterday"),
			(Use, "use_shield"),
		)
		for button, text in bad:
			with self.subTest(text), self.assertRaises((TypeError, ValueError)):
				button.unpack(text)
