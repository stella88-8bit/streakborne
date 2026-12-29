from datetime import datetime, time
from unittest.mock import patch

from aiogram.exceptions import TelegramBadRequest

from clock import GAME_ZONE, today
from main import publish_commands
from services import reminders
from tests.support import BotTestCase, days_ago
from texts import CHOOSE_PATH


class RegistrationTest(BotTestCase):
	async def register(self, name="Aziz", hero_class="mage", user_id=1):
		await self.say("/start", user_id)
		await self.tap("lang_en", user_id)
		await self.say(name, user_id)
		return await self.tap(f"class_{hero_class}", user_id)

	async def test_full_path(self):
		self.assertEqual(await self.say("/start"), ["Choose your language / Выбери язык"])
		self.assertEqual(
			await self.tap("lang_en"), ["The night is long, stranger. What is your name, hunter?"]
		)
		self.assertEqual(await self.say("Aziz"), [CHOOSE_PATH])
		self.assertEqual(
			await self.tap("class_mage"),
			[
				"Hunter Aziz has awakened.",
				"If oaths remain unkept, I will call you at 21:00. /remind off to silence me.",
				"Choose your first oath:",
			],
		)
		hero = await self.hero()
		self.assertEqual((hero["name"], hero["hero_class"]), ("Aziz", "Mage"))
		self.assertEqual(hero["checked_day"], days_ago(1))
		self.assertEqual(await self.say("/start"), ["Welcome back, Aziz. The hunt continues."])

	async def register_at(self, hour):
		moment = datetime.combine(today(), time(hour), GAME_ZONE)
		with patch.object(reminders, "now", lambda: moment):
			await self.register()
		return await self.hero()

	async def test_new_hero_is_reminded_in_the_evening(self):
		hero = await self.register_at(10)
		self.assertEqual((hero["remind_at"], hero["reminded_day"]), (time(21), None))

	async def test_late_newcomer_is_not_called_the_same_evening(self):
		hero = await self.register_at(22)
		self.assertEqual((hero["remind_at"], hero["reminded_day"]), (time(21), today()))

	async def test_second_class_tap_changes_nothing(self):
		await self.register()
		self.assertEqual(await self.tap("class_rogue"), ["This button has gone cold."])
		self.assertEqual((await self.hero())["hero_class"], "Mage")

	async def test_bad_names(self):
		await self.say("/start")
		await self.tap("lang_en")
		for name in ("x" * 31, "   ", "\u200b"):
			self.assertEqual(await self.say(name), ["A name must be 1-30 characters. Speak again."])
		self.assertEqual(await self.say("/stats"), ["Answer the question above or press Cancel."])

	async def test_name_cannot_fake_a_row_in_top(self):
		await self.register("Bo\n1. King, level 99")
		self.assertEqual((await self.hero())["name"], "Bo 1. King, level 99")

	async def test_cancel(self):
		await self.say("/start")
		await self.tap("lang_en")
		self.assertEqual(
			await self.say("Cancel"), ["The rite is abandoned. Send /start to awaken."]
		)
		await self.add_hero()
		self.assertEqual(await self.say("Cancel"), ["The rite is abandoned."])

	async def test_strangers_are_sent_to_start(self):
		menu = ("✅ Today", "📋 Habits", "🧙 Hero", "🛒 Shop")
		for text in (*menu, "/inventory", "/stats", "/top", "/remind"):
			self.assertEqual(await self.say(text), ["You have not awakened. Send /start"], text)
		buttons = ("add_habit", "ready_read", "buy_1_0", "use_potion", "arch_1", "drop_1")
		for data in (*buttons, "habits_archive", "open_stats", "remind_off"):
			self.assertEqual(await self.tap(data), ["You have not awakened. Send /start"], data)

	async def test_groups_are_ignored(self):
		group = {"id": -5, "type": "supergroup", "title": "Friends"}
		self.assertEqual(await self.say("/start", chat=group), [])
		self.assertEqual(await self.say("hello", chat=group), [])

	async def test_unknown_button(self):
		self.assertEqual(await self.tap("something_else"), ["This button has gone cold."])

	async def test_links_in_names_show_no_preview(self):
		await self.say("/help")
		self.assertTrue(self.bot.default.link_preview_is_disabled)

	async def test_command_menu_lists_every_command_of_the_help(self):
		await publish_commands(self.bot)
		menu = self.telegram.calls[-1].commands
		await self.say("/help")
		help_text = self.telegram.texts[0]
		self.assertEqual(
			[command.command for command in menu],
			["start", "about", "help", "inventory", "stats", "top", "remind", "language"],
		)
		for command in menu:
			self.assertIn(f"/{command.command}", help_text)

	async def test_bot_starts_even_if_the_menu_is_refused(self):
		def refused(method):
			return TelegramBadRequest(method=method, message="no")

		self.telegram.failures["SetMyCommands"] = [refused]
		await publish_commands(self.bot)
