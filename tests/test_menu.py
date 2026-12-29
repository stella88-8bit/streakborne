"""Where the buttons are and where they lead."""

from datetime import time

from aiogram.types import InlineKeyboardMarkup

from tests.support import BotTestCase, days_ago

MENU = [["✅ Today"], ["📋 Habits", "🧙 Hero"], ["🛒 Shop", "❓ Guide"]]


class MenuCase(BotTestCase):
	def buttons(self):
		"""(label, data) of every inline button in the answers."""
		return [
			(button.text, button.callback_data)
			for call in self.telegram.calls
			if isinstance(getattr(call, "reply_markup", None), InlineKeyboardMarkup)
			for row in call.reply_markup.inline_keyboard
			for button in row
		]

	def labels(self):
		return [label for label, _ in self.buttons()]

	def data(self):
		return [data for _, data in self.buttons()]

	def reply_data(self):
		"""The buttons of the new message only, not of a redrawn one."""
		reply = next(c for c in self.telegram.calls if type(c).__name__ == "SendMessage")
		return [b.callback_data for row in reply.reply_markup.inline_keyboard for b in row]


class ReplyKeyboardTest(MenuCase):
	async def test_today_has_its_own_row(self):
		await self.add_hero()
		await self.say("/start")
		rows = self.telegram.calls[0].reply_markup.keyboard
		self.assertEqual([[button.text for button in row] for row in rows], MENU)

	async def test_an_old_keyboard_still_works(self):
		await self.add_hero()
		for new, old in (
			("✅ Today", "Today"),
			("📋 Habits", "My habits"),
			("🧙 Hero", "Hero"),
			("🛒 Shop", "Shop"),
			("❓ Guide", "About"),
		):
			answer = await self.say(new)
			self.assertTrue(answer, new)
			self.assertEqual(await self.say(old), answer, old)

	async def test_menu_buttons_are_not_taken_as_a_habit_title(self):
		await self.add_hero()
		await self.tap("add_habit")
		for text in ("✅ Today", "🧙 Hero", "🛒 Shop"):
			self.assertEqual(await self.say(text), ["Answer the question above or press Cancel."])


class HabitButtonsTest(MenuCase):
	async def asyncSetUp(self):
		await super().asyncSetUp()
		await self.add_hero()

	async def test_empty_today_offers_to_add(self):
		self.assertEqual(await self.say("✅ Today"), ["You have sworn no oaths."])
		self.assertEqual(self.data(), ["add_habit"])

	async def test_habits_screen_keeps_archive_behind_one_button(self):
		await self.say("📋 Habits")
		self.assertEqual(self.data(), ["add_habit"])
		await self.add_habit()
		await self.add_habit(title="Run")
		await self.say("📋 Habits")
		self.assertEqual(self.data(), ["add_habit", "habits_archive"])

	async def test_archive_asks_first(self):
		habit_id = await self.add_habit(streak=5)
		await self.tap("habits_archive")
		self.assertEqual(self.buttons(), [("Read", f"arch_{habit_id}"), ("⬅️ Back", "habits_list")])
		self.assertEqual(
			(await self.tap(f"arch_{habit_id}"))[0],
			'Archive "Read"? Its streak (5) will be lost, the history stays.',
		)
		self.assertEqual(self.data(), [f"drop_{habit_id}", "habits_archive"])
		self.assertTrue((await self.habit(habit_id))["is_active"])

		await self.tap(f"drop_{habit_id}")
		self.assertFalse((await self.habit(habit_id))["is_active"])

	async def test_back_returns_to_the_list(self):
		await self.add_habit()
		self.assertEqual((await self.tap("habits_list"))[0], "Your oaths:\nRead (medium), streak 0")

	async def test_difficulty_buttons_show_what_is_at_stake(self):
		await self.tap("add_habit")
		await self.say("Run")
		self.assertEqual(
			self.labels(),
			[
				"Easy: +10 XP, -5 HP if missed",
				"Medium: +20 XP, -10 HP if missed",
				"Hard: +35 XP, -15 HP if missed",
			],
		)

	async def test_an_own_habit_can_be_marked_at_once(self):
		await self.tap("add_habit")
		await self.say("Run")
		self.assertEqual(
			await self.tap("diff_easy"), ["The oath is sworn: Run.", "Already done? Mark it."]
		)
		self.assertEqual(self.data(), [f"done_1_{days_ago(0)}"])


class HeroButtonsTest(MenuCase):
	async def test_hero_opens_the_four_screens(self):
		await self.add_hero()
		await self.say("🧙 Hero")
		self.assertEqual(
			self.data(),
			[
				"open_inventory",
				"open_stats",
				"open_top",
				"open_reminder",
				"open_language",
			],
		)
		for data, start in (
			("open_inventory", "Your satchel is empty."),
			("open_stats", "Your chronicle is empty."),
			("open_top", "Mightiest hunters:"),
			("open_reminder", "Daily call:"),
		):
			self.assertTrue((await self.tap(data))[0].startswith(start), data)

	async def test_inventory_from_hero_is_the_players_own(self):
		await self.add_hero()
		await self.give("potion", 2)
		self.assertEqual((await self.tap("open_inventory"))[0], "Your belongings:\nPotion: 2")
		self.assertEqual(self.data(), ["use_potion"])

	async def test_reminder_buttons_mark_the_chosen_time(self):
		await self.add_hero(remind_at=time(21))
		self.assertEqual(
			(await self.tap("open_reminder"))[0],
			"Daily call: 21:00.\nAnother time: /remind 07:30",
		)
		self.assertEqual(self.labels(), ["09:00", "18:00", "📍 21:00", "🔕 Off"])

		await self.tap("remind_09:00")
		self.assertEqual((await self.hero())["remind_at"], time(9))
		self.assertEqual(self.labels(), ["📍 09:00", "18:00", "21:00", "🔕 Off"])

		await self.tap("remind_off")
		self.assertIsNone((await self.hero())["remind_at"])
		self.assertEqual(self.labels(), ["09:00", "18:00", "21:00", "📍 🔕 Off"])

	async def test_remind_without_a_time_shows_the_same_screen(self):
		await self.add_hero()
		self.assertEqual(
			await self.say("/remind"), ["Daily call: off.\nAnother time: /remind 07:30"]
		)


class ShopButtonsTest(MenuCase):
	async def test_shop_says_what_items_do(self):
		await self.add_hero()
		text = (await self.say("🛒 Shop"))[0]
		for line in ("Potion: +30 HP", "Shield: ", "Scroll: double XP"):
			self.assertIn(line, text)

	async def test_a_bought_item_can_be_used_at_once(self):
		await self.add_hero(coins=500, hp=50)
		potion = await self.value("select id from items where code = 'potion'")
		await self.tap(f"buy_{potion}_0")
		self.assertEqual(self.reply_data(), ["use_potion", "open_inventory"])
		shield = await self.value("select id from items where code = 'shield'")
		self.assertEqual(
			(await self.tap(f"buy_{shield}_0"))[0], "Shield is yours. It works by itself."
		)
		self.assertEqual(self.reply_data(), ["open_inventory"])


class CurrentPageTest(MenuCase):
	async def test_about_marks_the_open_page(self):
		def marked():
			return [label for label in self.labels() if label.startswith("📍")]

		await self.say("❓ Guide")
		self.assertEqual(marked(), ["📍 Basics"])
		await self.tap("about_habits")
		self.assertEqual(marked(), ["📍 Habits"])

	async def test_classes_are_explained_before_the_choice(self):
		await self.say("/start")
		await self.tap("lang_en")
		self.assertEqual(
			await self.say("Aziz"),
			[
				"Choose your path:\n"
				"Warrior - 20% less damage\n"
				"Mage - 10% more XP\n"
				"Rogue - 20% more coins"
			],
		)
