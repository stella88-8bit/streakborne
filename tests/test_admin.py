from aiogram.exceptions import TelegramBadRequest

from config import parse_ids
from main import publish_commands
from tests.support import BotTestCase, days_ago, dispatcher
from texts import CHOOSE_PATH

ADMIN, PLAYER = 1, 2
TABLES_OF_A_PLAYER = ("habits", "inventory", "achievements")


def refused(method):
	return TelegramBadRequest(method=method, message="message is not modified")


class AdminCase(BotTestCase):
	async def asyncSetUp(self):
		await super().asyncSetUp()
		dispatcher["admins"] = frozenset({ADMIN})
		self.addCleanup(dispatcher.workflow_data.__setitem__, "admins", frozenset())

	async def add_everything(self, user_id):
		"""A hero with a row in every table that belongs to a player."""
		await self.add_hero(user_id)
		habit_id = await self.add_habit(user_id=user_id)
		await self.add_mark(habit_id, 0)
		await self.give("potion", user_id=user_id)
		await self.query("insert into achievements (user_id, code) values ($1, 'x')", user_id)

	async def rows_of(self, user_id):
		counts = [
			await self.value(f"select count(*) from {table} where user_id = $1", user_id)
			for table in TABLES_OF_A_PLAYER
		]
		heroes = await self.value("select count(*) from users where telegram_id = $1", user_id)
		return [heroes, *counts]

	def buttons(self):
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		return [button.callback_data for row in rows for button in row]


class AccessTest(AdminCase):
	async def test_a_player_gets_no_admin_answer(self):
		await self.add_everything(PLAYER)
		for text in (
			"/admin",
			"/players",
			"/player 2",
			"/set coins 9999",
			"/give potion 9",
			"/wipe 2",
			"/broadcast hi",
			"/remindnow",
			"Admin",
			"Reset me",
		):
			self.assertEqual(await self.say(text, PLAYER), [], text)
		self.assertEqual((await self.hero(PLAYER))["coins"], 0)

	async def test_a_forged_button_does_nothing(self):
		await self.add_everything(PLAYER)
		for data in ("wipe_2", "adm_players", "adm_reset", "adm_broadcast"):
			self.assertEqual(await self.tap(data, PLAYER), ["This button has gone cold."], data)
		self.assertEqual(await self.rows_of(PLAYER), [1, 1, 1, 1])

	async def test_only_the_admin_keyboard_has_admin_buttons(self):
		for user_id, expected in ((ADMIN, True), (PLAYER, False)):
			await self.add_hero(user_id)
			await self.say("/start", user_id)
			rows = self.telegram.calls[0].reply_markup.keyboard
			labels = [button.text for row in rows for button in row]
			self.assertEqual("Reset me" in labels, expected)
			self.assertEqual("Admin" in labels, expected)

	async def test_admin_button_is_not_taken_as_a_name(self):
		await self.say("/start")
		await self.tap("lang_en")
		self.assertIn("Admin panel", (await self.say("Admin"))[0])
		self.assertEqual(await self.say("Aziz"), [CHOOSE_PATH])

	async def test_command_menu_of_the_admin_has_more(self):
		await publish_commands(self.bot, frozenset({ADMIN}))
		everyone, admin = self.telegram.calls
		self.assertNotIn("wipe", [command.command for command in everyone.commands])
		self.assertIn("wipe", [command.command for command in admin.commands])
		self.assertEqual(admin.scope.chat_id, ADMIN)

	def test_admin_ids_from_the_settings(self):
		self.assertEqual(parse_ids(" 1, 22 ,"), frozenset({1, 22}))
		self.assertEqual(parse_ids(None), frozenset())
		with self.assertRaises(SystemExit):
			parse_ids("me")


class PanelTest(AdminCase):
	async def test_panel_counts_the_game(self):
		await self.add_everything(PLAYER)
		reply = (await self.say("/admin"))[0]
		self.assertEqual(reply, "Admin panel\nPlayers: 1\nActive habits: 1\nMarks today: 1")
		self.assertEqual(self.buttons(), ["adm_players", "adm_help", "adm_panel", "adm_reset"])
		self.assertIn("Hero2", (await self.tap("adm_players"))[0])
		self.assertIn("/wipe", (await self.tap("adm_help"))[0])

	async def test_the_open_page_is_marked(self):
		def marked():
			rows = self.telegram.calls[0].reply_markup.inline_keyboard
			return [b.text for row in rows for b in row if b.text.startswith("📍")]

		await self.say("/admin")
		self.assertEqual(marked(), ["📍 Summary"])
		await self.tap("adm_players")
		self.assertEqual(marked(), ["📍 Players"])
		await self.tap("adm_help")
		self.assertEqual(marked(), ["📍 Commands"])

	async def test_player_card(self):
		await self.add_everything(PLAYER)
		card = (await self.say("/player 2"))[0]
		for part in ("Hero2 (2)", "Rogue, level 1", "Read (medium)", "Potion: 1"):
			self.assertIn(part, card)
		self.assertEqual(await self.say("/player 77"), ["No such player."])

	async def test_set_changes_one_number(self):
		await self.add_hero(ADMIN, xp=90, level=3)
		await self.add_hero(PLAYER)
		await self.say("/set coins 500")
		await self.say("/set hp 1 2")
		await self.say("/set level 1")
		me = await self.hero(ADMIN)
		self.assertEqual((me["coins"], me["level"], me["xp"]), (500, 1, 90))
		self.assertEqual((await self.hero(PLAYER))["hp"], 1)

	async def test_set_keeps_the_numbers_possible(self):
		await self.add_hero(ADMIN, level=3, xp=250)
		await self.say("/set level 1")
		self.assertEqual((await self.hero())["xp"], 99)
		for text in ("/set hp 0", "/set hp 101", "/set xp 100", "/set level 0"):
			self.assertIn("must be", (await self.say(text))[0], text)
		for text in ("/set mana 5", "/set hp", "/set hp ten", "/set coins -1", "/set"):
			self.assertTrue((await self.say(text))[0].startswith("Use /set"), text)
		hero = await self.hero()
		self.assertEqual((hero["hp"], hero["level"], hero["coins"]), (100, 1, 0))

	async def test_give_items(self):
		await self.add_hero(ADMIN)
		await self.say("/give potion 3")
		await self.say("/give potion 2")
		self.assertEqual(await self.left("potion"), 5)
		self.assertEqual(await self.say("/give sword 1"), ["No such item."])
		self.assertEqual(await self.say("/give potion 1 77"), ["No such player."])

	async def test_remind_now(self):
		await self.add_hero(ADMIN)
		await self.add_habit()
		self.assertEqual(await self.say("/remindnow"), ["The candle flickers. Unfinished:\nRead"])
		await self.tap(f"done_1_{days_ago(0)}")
		self.assertEqual(await self.say("/remindnow"), ["Nothing is unfinished."])


class EraseTest(AdminCase):
	async def test_reset_asks_first_and_then_lets_me_start_over(self):
		await self.add_everything(ADMIN)
		await self.add_everything(PLAYER)
		self.assertIn("Erase your hero", (await self.say("Reset me"))[0])
		self.assertEqual(self.buttons(), ["wipe_1", "adm_cancel"])
		self.assertEqual(await self.rows_of(ADMIN), [1, 1, 1, 1])

		await self.tap("wipe_1")
		self.assertEqual(await self.rows_of(ADMIN), [0, 0, 0, 0])
		self.assertEqual(await self.rows_of(PLAYER), [1, 1, 1, 1])
		self.assertEqual(await self.value("select count(*) from habit_logs"), 1)
		self.assertIn("Choose your language", (await self.say("/start"))[0])

	async def test_cancel_keeps_everything(self):
		await self.add_everything(ADMIN)
		await self.say("Reset me")
		self.assertEqual((await self.tap("adm_cancel"))[0], "Nothing was changed.")
		self.assertEqual(await self.rows_of(ADMIN), [1, 1, 1, 1])

	async def test_wipe_another_player(self):
		await self.add_everything(PLAYER)
		self.assertIn("Erase Hero2", (await self.say("/wipe 2"))[0])
		await self.tap("wipe_2")
		self.assertEqual(await self.rows_of(PLAYER), [0, 0, 0, 0])
		self.assertEqual((await self.tap("wipe_2"))[0], "There is nothing to erase.")
		self.assertEqual(await self.say("/wipe 2"), ["No such player."])


class BroadcastTest(AdminCase):
	async def test_sends_once_and_only_after_yes(self):
		await self.add_hero(ADMIN)
		await self.add_hero(PLAYER)
		preview = (await self.say("/broadcast The gates open\nat dawn"))[0]
		self.assertEqual(preview, "Send this to 2 players?\n\nThe gates open\nat dawn")

		replies = await self.tap("adm_broadcast", under=preview)
		self.assertEqual(replies[:2], ["The gates open\nat dawn"] * 2)
		self.assertIn("Sent to 2 of 2.", replies)

		# the second tap: Telegram says the buttons are already gone
		self.telegram.failures["EditMessageReplyMarkup"] = [refused]
		self.assertEqual(await self.tap("adm_broadcast", under=preview), ["Already sent."])
