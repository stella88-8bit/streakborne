import asyncio

from clock import today
from tests.support import BotTestCase, days_ago


class ShopTest(BotTestCase):
	async def test_shop_is_filled_at_the_start(self):
		await self.add_hero(coins=5)
		self.assertTrue(
			(await self.say("Shop"))[0].startswith("The merchant waits. Your coins: 5\n")
		)
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		self.assertEqual(
			[row[0].text for row in rows],
			["Potion - 50 coins", "Shield - 80 coins", "Scroll - 120 coins"],
		)

	async def test_coins_never_go_below_zero(self):
		await self.add_hero(coins=120)
		potion = await self.value("select id from items where code = 'potion'")
		await asyncio.gather(*(self.tap(f"buy_{potion}_0") for _ in range(5)))
		await self.tap(f"buy_{potion}_1")
		self.assertEqual((await self.hero())["coins"], 20)
		self.assertEqual(await self.left("potion"), 2)
		self.assertEqual(await self.tap(f"buy_{potion}_2"), ["Not enough coins, hunter."])

	def shelf_button(self, row):
		"""The data of a button in the shop message the bot has just sent or redrawn."""
		keyboard = next(
			c.reply_markup for c in self.telegram.calls if getattr(c, "reply_markup", None)
		)
		return keyboard.inline_keyboard[row][0].callback_data

	async def test_impatient_taps_on_one_button_buy_one_item(self):
		await self.add_hero(coins=500)
		await self.say("Shop")
		shield = self.shelf_button(1)
		for _ in range(5):
			await self.tap(shield)
		self.assertEqual((await self.hero())["coins"], 420)
		self.assertEqual(await self.left("shield"), 1)

	async def test_the_redrawn_button_buys_one_more(self):
		await self.add_hero(coins=500)
		await self.say("Shop")
		await self.tap(self.shelf_button(1))
		await self.tap(self.shelf_button(1))
		self.assertEqual(await self.left("shield"), 2)

	async def test_unknown_item(self):
		await self.add_hero(coins=120)
		self.assertEqual(await self.tap("buy_999_0"), ["This button has gone cold."])

	async def test_potion(self):
		await self.add_hero(hp=80)
		self.assertEqual(await self.tap("use_potion"), ["You do not have that."])
		await self.give("potion", 2)
		self.assertEqual(await self.tap("use_potion"), ["Warmth returns. HP: 100/100"])

	async def test_useless_potion_is_not_spent(self):
		await self.add_hero(hp=100)
		await self.give("potion")
		self.assertEqual(await self.tap("use_potion"), ["You have no wounds to close."])
		self.assertEqual(await self.left("potion"), 1)

	async def test_scroll_doubles_xp_and_the_second_one_is_not_spent(self):
		await self.add_hero()
		await self.give("scroll", 2)
		self.assertEqual(await self.tap("use_scroll"), ["Tonight, XP is doubled."])
		self.assertEqual((await self.hero())["double_day"], today())
		self.assertEqual(await self.tap("use_scroll"), ["XP is already doubled tonight."])
		self.assertEqual(await self.left("scroll"), 1)
		habit_id = await self.add_habit(age=0)
		self.assertIn("+40 XP, +12 coins", (await self.tap(f"done_{habit_id}_{today()}"))[0])

	async def test_inventory(self):
		await self.add_hero()
		self.assertEqual(await self.say("/inventory"), ["Your satchel is empty."])
		await self.give("shield")
		await self.give("potion", 2)
		self.assertEqual(await self.say("/inventory"), ["Your belongings:\nPotion: 2\nShield: 1"])
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		self.assertEqual([row[0].callback_data for row in rows], ["use_potion"])


class StatsTest(BotTestCase):
	async def test_stats(self):
		await self.add_hero()
		self.assertEqual(await self.say("/stats"), ["Your chronicle is empty."])
		habit_id = await self.add_habit()
		for age in (0, 6, 7, 29, 30):
			await self.add_mark(habit_id, age)
		self.assertEqual(
			await self.say("/stats"), ["Your chronicle:\nRead: 2 in 7 days, 4 in 30 days"]
		)

	async def test_top_shows_ten_and_your_place(self):
		await self.add_hero(1)
		for user_id in range(2, 14):
			await self.add_hero(user_id, level=9)
		lines = (await self.say("/top"))[0].split("\n")
		self.assertEqual(len(lines), 12)
		self.assertEqual(lines[1], "1. Hero2, level 9, 0 XP")
		self.assertEqual(lines[-1], "Your place: 13")

	async def test_hero(self):
		await self.add_hero(level=2, xp=30, coins=4)
		await self.add_habit(streak=6)
		self.assertEqual(
			await self.say("Hero"),
			[
				"Hero1, level 2\nClass: Rogue\nXP: 30/200\nHP: 100/100\nCoins: 4\n"
				"Best streak: 6\nOaths: 1/30, new a day: 9\nAchievements: none yet"
			],
		)

	async def test_hero_shows_the_class_and_the_achievements(self):
		await self.add_hero(hero_class="Mage")
		habit_id = await self.add_habit(streak=6)
		await self.tap(f"done_{habit_id}_{days_ago(0)}")
		reply = (await self.say("Hero"))[0]
		self.assertIn("Class: Mage", reply)
		self.assertIn("Achievements: First deed, Streak of 7", reply)

	async def test_unexpected_error_is_answered(self):
		await self.add_hero()
		await self.query("alter table achievements rename to hidden")
		self.addAsyncCleanup(self.query, "alter table hidden rename to achievements")
		habit_id = await self.add_habit(age=0)
		self.assertEqual(
			await self.tap(f"done_{habit_id}_{days_ago(0)}"),
			["The night swallowed that. Try again."],
		)
		# the transaction was cancelled, so the player can simply try again
		self.assertEqual((await self.hero())["xp"], 0)
