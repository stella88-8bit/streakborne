"""Two languages, the choice between them and the greeting after a restart."""

import ast
import string
import unittest
from datetime import time
from pathlib import Path
from unittest.mock import patch

from aiogram.exceptions import TelegramForbiddenError

from clock import GAME_ZONE, today
from i18n import speak
from ru import RU
from services import reminders
from services.greeting import greet
from tests.support import BotTestCase, days_ago

ROOT = Path(__file__).parent.parent


def marked_phrases():
	"""Every literal passed to tr() or N_() in the code of the bot."""
	for path in ROOT.rglob("*.py"):
		if path.relative_to(ROOT).parts[0] in ("tests", ".venv", "venv"):
			continue
		for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
			if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.args):
				continue
			first = node.args[0]
			if node.func.id in ("tr", "N_") and isinstance(first, ast.Constant):
				yield first.value


def fields(text):
	return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


class DictionaryTest(unittest.TestCase):
	def test_every_phrase_has_a_translation_with_the_same_gaps(self):
		phrases = set(marked_phrases())
		self.assertGreater(len(phrases), 100)
		self.assertEqual(sorted(phrases - set(RU)), [])
		for phrase in phrases:
			self.assertEqual(fields(RU[phrase]), fields(phrase), phrase)

	def test_no_translation_is_left_over(self):
		self.assertEqual(sorted(set(RU) - set(marked_phrases())), [])


class LanguageCase(BotTestCase):
	def reply_labels(self):
		return [b.text for row in self.telegram.calls[0].reply_markup.keyboard for b in row]

	def inline_labels(self):
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		return [b.text for row in rows for b in row]


class ChoiceTest(LanguageCase):
	async def test_a_new_player_picks_a_language_first(self):
		self.assertEqual(await self.say("/start"), ["Choose your language / Выбери язык"])
		self.assertEqual(self.inline_labels(), ["English", "Русский"])
		self.assertEqual(await self.say("Aziz"), ["Choose your language / Выбери язык"])

		self.assertIn("Как тебя зовут", (await self.tap("lang_ru"))[0])
		self.assertEqual(self.reply_labels(), ["Отмена"])
		self.assertIn("Воин", (await self.say("Aziz"))[0])
		self.assertIn("пробуждается", (await self.tap("class_mage"))[0])
		self.assertEqual((await self.hero())["language"], "ru")

	async def test_the_menu_is_translated_and_its_buttons_work(self):
		await self.add_hero(language="ru")
		await self.say("/start")
		self.assertEqual(
			self.reply_labels(),
			["✅ Сегодня", "📋 Привычки", "🧙 Герой", "🛒 Лавка", "❓ Справка"],
		)
		for label, start in (
			("✅ Сегодня", "У тебя нет клятв."),
			("📋 Привычки", "У тебя нет клятв."),
			("🧙 Герой", "Hero1, уровень 1"),
			("🛒 Лавка", "Торговец ждёт."),
			("❓ Справка", "Streakborne превращает"),
		):
			self.assertTrue((await self.say(label))[0].startswith(start), label)

	async def test_the_language_can_be_changed(self):
		await self.add_hero()
		await self.say("/language")
		self.assertEqual(self.inline_labels(), ["📍 English", "Русский"])
		await self.say("Hero")
		self.assertIn("🌐 Language", self.inline_labels())
		self.assertEqual((await self.tap("open_language"))[0], "Choose your language / Выбери язык")

		self.assertEqual((await self.tap("lang_ru"))[0], "Теперь я говорю по-русски.")
		self.assertEqual((await self.hero())["language"], "ru")
		self.assertTrue((await self.say("/top"))[0].startswith("Сильнейшие охотники:"))
		await self.tap("lang_en")
		self.assertTrue((await self.say("/top"))[0].startswith("Mightiest hunters:"))

	async def test_the_language_can_be_picked_before_the_start(self):
		await self.say("/language")
		self.assertIn("Как тебя зовут", (await self.tap("lang_ru"))[0])
		self.assertIn("Воин", (await self.say("Aziz"))[0])

	async def test_the_language_can_be_changed_at_the_name_question(self):
		await self.say("/start")
		await self.tap("lang_en")
		await self.say("/language")
		self.assertIn("Как тебя зовут", (await self.tap("lang_ru"))[0])
		self.assertIn("Воин", (await self.say("Aziz"))[0])

	async def test_the_language_can_be_changed_at_the_class_question(self):
		await self.say("/start")
		await self.tap("lang_en")
		await self.say("Aziz")
		self.assertIn("Воин", (await self.tap("lang_ru"))[0])
		await self.tap("class_mage")
		hero = await self.hero()
		self.assertEqual((hero["name"], hero["language"]), ("Aziz", "ru"))

	async def test_refusals_and_ready_habits_follow_the_language(self):
		await self.add_hero(language="ru")
		potion = await self.value("select id from items where code = 'potion'")
		self.assertEqual(await self.tap(f"buy_{potion}_0"), ["Не хватает монет, охотник."])
		self.assertIn("Прочитать 10 страниц", (await self.tap("ready_read"))[0])
		self.assertEqual(await self.tap("ready_read"), ["Эта клятва уже дана."])
		# the same habit in the other language is still the same habit
		await self.tap("lang_en")
		self.assertEqual(await self.tap("ready_read"), ["This oath is already sworn."])


class OwnMessagesTest(LanguageCase):
	async def test_each_player_is_reminded_in_their_language(self):
		for user_id, code in ((1, "en"), (2, "ru")):
			await self.add_hero(user_id, language=code, remind_at=time(0))
			await self.add_habit(user_id=user_id)
		moment = __import__("datetime").datetime.combine(today(), time(12), GAME_ZONE)
		with patch.object(reminders, "now", lambda: moment):
			await reminders.send_reminders(self.bot, self.pool)
		texts = {call.chat_id: call.text.split("\n")[0] for call in self.telegram.calls}
		self.assertEqual(
			texts, {1: "The candle flickers. Unfinished:", 2: "Свеча дрожит. Не сделано:"}
		)

	async def test_dawn_report_is_translated(self):
		await self.add_hero(language="ru", checked=2)
		await self.add_mark(await self.add_habit(), 2)
		reply = (await self.say("✅ Сегодня"))[0]
		self.assertTrue(reply.startswith("Рассвет."), reply)
		self.assertEqual((await self.hero())["checked_day"], days_ago(1))


class GreetingTest(LanguageCase):
	async def test_everyone_is_greeted_after_a_restart(self):
		await self.add_hero(1)
		await self.add_hero(2, language="ru")
		self.telegram.calls.clear()
		with speak("ru"):
			# the language of whoever ran before must not leak into the greeting
			await greet(self.bot, self.pool, frozenset({1}))

		sent = {c.chat_id: c for c in self.telegram.calls if type(c).__name__ == "SendMessage"}
		self.assertEqual(sent[1].text, "The flame burns again. I am back on watch, hunter.")
		self.assertEqual(sent[2].text, "Пламя снова горит. Я опять на страже, охотник.")
		labels = [b.text for row in sent[1].reply_markup.keyboard for b in row]
		self.assertIn("Reset me", labels)

		menus = {c.scope.chat_id: c for c in self.telegram.calls if hasattr(c, "commands")}
		self.assertIn("wipe", [command.command for command in menus[1].commands])
		self.assertEqual(
			[c.description for c in menus[2].commands if c.command == "top"],
			["Сильнейшие охотники"],
		)

	async def test_a_blocked_player_does_not_stop_the_others(self):
		await self.add_hero(1)
		await self.add_hero(2)

		def blocked(method):
			return TelegramForbiddenError(method=method, message="bot was blocked")

		self.telegram.failures["SendMessage"] = [blocked]
		self.telegram.calls.clear()
		await greet(self.bot, self.pool, frozenset())
		self.assertEqual(len(self.telegram.texts), 1)
