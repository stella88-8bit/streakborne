from aiogram.exceptions import TelegramBadRequest

from main import publish_commands
from tests.support import BotTestCase, days_ago


class RegistrationTest(BotTestCase):
	async def register(self, name="Aziz", hero_class="mage", user_id=1):
		await self.say("/start", user_id)
		await self.say(name, user_id)
		return await self.tap(f"class_{hero_class}", user_id)

	async def test_full_path(self):
		self.assertEqual(
			await self.say("/start"), ["The night is long, stranger. What is your name, hunter?"]
		)
		self.assertEqual(await self.say("Aziz"), ["Choose your path: Warrior, Mage or Rogue."])
		self.assertEqual(
			await self.tap("class_mage"), ["Hunter Aziz has awakened.", "Choose your first oath:"]
		)
		hero = await self.hero()
		self.assertEqual((hero["name"], hero["hero_class"]), ("Aziz", "Mage"))
		self.assertEqual(hero["checked_day"], days_ago(1))
		self.assertEqual(await self.say("/start"), ["Welcome back, Aziz. The hunt continues."])

	async def test_second_class_tap_changes_nothing(self):
		await self.register()
		self.assertEqual(await self.tap("class_rogue"), ["This button has gone cold."])
		self.assertEqual((await self.hero())["hero_class"], "Mage")

	async def test_bad_names(self):
		await self.say("/start")
		for name in ("x" * 31, "   ", "\u200b"):
			self.assertEqual(await self.say(name), ["A name must be 1-30 characters. Speak again."])
		self.assertEqual(await self.say("/stats"), ["Answer the question above or press Cancel."])

	async def test_name_cannot_fake_a_row_in_top(self):
		await self.register("Bo\n1. King, level 99")
		self.assertEqual((await self.hero())["name"], "Bo 1. King, level 99")

	async def test_cancel(self):
		await self.say("/start")
		self.assertEqual(
			await self.say("Cancel"), ["The rite is abandoned. Send /start to awaken."]
		)
		await self.add_hero()
		self.assertEqual(await self.say("Cancel"), ["The rite is abandoned."])

	async def test_strangers_are_sent_to_start(self):
		for text in ("Today", "My habits", "Hero", "Shop", "/inventory", "/stats", "/top"):
			self.assertEqual(await self.say(text), ["You have not awakened. Send /start"], text)
		for data in ("add_habit", "ready_read", "buy_1", "use_potion", "arch_1"):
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
			["start", "help", "inventory", "stats", "top", "remind"],
		)
		for command in menu:
			self.assertIn(f"/{command.command}", help_text)

	async def test_bot_starts_even_if_the_menu_is_refused(self):
		def refused(method):
			return TelegramBadRequest(method=method, message="no")

		self.telegram.failures["SetMyCommands"] = [refused]
		await publish_commands(self.bot)
