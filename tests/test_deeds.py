import asyncio

from aiogram.exceptions import TelegramBadRequest

from tests.support import BotTestCase, days_ago

TODAY = "Tonight's hunt:"


def not_modified(method):
	return TelegramBadRequest(method=method, message="message is not modified")


class DeedsTest(BotTestCase):
	async def mark(self, habit_id, under=TODAY):
		return await self.tap(f"done_{habit_id}_{days_ago(0)}", under=under)

	async def undo(self, habit_id):
		return await self.tap(f"undo_{habit_id}_{days_ago(0)}", under=TODAY)

	def drawn_list(self):
		"""Button labels of the list the bot has just redrawn."""
		for call in self.telegram.calls:
			if type(call).__name__ == "EditMessageReplyMarkup":
				return [
					[button.text for button in row] for row in call.reply_markup.inline_keyboard
				]
		return None

	async def test_mark_rewards_once(self):
		await self.add_hero(hero_class="Mage")
		habit_id = await self.add_habit(age=0)
		self.assertEqual(
			await self.mark(habit_id),
			["+22 XP, +10 coins, streak 1. Well hunted.\nAchievement earned: First deed"],
		)
		self.assertEqual(await self.mark(habit_id), ["This deed is already done."])
		hero = await self.hero()
		self.assertEqual((hero["xp"], hero["coins"]), (22, 10))

	async def test_quick_taps_reward_once(self):
		await self.add_hero()
		habit_id = await self.add_habit(age=0)
		await asyncio.gather(*(self.mark(habit_id) for _ in range(5)))
		self.assertEqual((await self.hero())["xp"], 20)

	async def test_two_habits_at_once_lose_nothing(self):
		await self.add_hero()
		ids = [await self.add_habit(age=0, title=title) for title in "ABCDE"]
		await asyncio.gather(*(self.mark(habit_id) for habit_id in ids))
		self.assertEqual((await self.hero())["xp"], 0)
		self.assertEqual((await self.hero())["level"], 2)

	async def test_reward_is_shown_even_if_the_list_cannot_be_redrawn(self):
		await self.add_hero()
		habit_id = await self.add_habit(age=0)
		self.telegram.failures["EditMessageReplyMarkup"] = [not_modified]
		self.assertIn("Well hunted.", (await self.mark(habit_id))[0])

	async def test_an_older_list_catches_up_instead_of_rewarding_again(self):
		await self.add_hero()
		habit_id = await self.add_habit(age=0)
		await self.say("Today")
		await self.say("Today")
		await self.mark(habit_id)
		# the same habit, tapped under the other message, which still shows it as open
		self.assertEqual(await self.mark(habit_id), ["This deed is already done."])
		self.assertEqual((await self.hero())["xp"], 20)
		self.assertEqual(self.drawn_list(), [["✅ Read", "Undo"]])

	async def test_an_older_undo_button_disappears(self):
		await self.add_hero()
		habit_id = await self.add_habit(age=0)
		await self.mark(habit_id)
		await self.undo(habit_id)
		self.assertEqual(await self.undo(habit_id), ["This button has gone cold."])
		self.assertEqual(self.drawn_list(), [["Read"]])

	async def test_yesterdays_button_is_cold(self):
		await self.add_hero()
		habit_id = await self.add_habit()
		self.assertEqual(
			await self.tap(f"done_{habit_id}_{days_ago(1)}"), ["This button has gone cold."]
		)

	async def test_closed_day_cannot_be_marked(self):
		# midnight passed between the tap and the lock
		await self.add_hero(checked=0)
		habit_id = await self.add_habit()
		self.assertEqual(await self.mark(habit_id), ["This button has gone cold."])
		self.assertEqual((await self.hero())["xp"], 0)

	async def test_level_up_heals_and_cannot_be_undone(self):
		await self.add_hero(xp=95, hp=40)
		habit_id = await self.add_habit(age=0)
		self.assertIn("Level 2. Your wounds close.", (await self.mark(habit_id))[0])
		hero = await self.hero()
		self.assertEqual((hero["level"], hero["xp"], hero["hp"]), (2, 15, 100))
		self.assertEqual(await self.undo(habit_id), ["What is done cannot be undone."])

	async def test_undo_takes_everything_back(self):
		await self.add_hero(xp=5, coins=7, hp=50)
		habit_id = await self.add_habit(age=1, streak=3)
		await self.mark(habit_id)
		self.assertEqual(await self.undo(habit_id), ["The deed is undone. -20 XP, -12 coins."])
		hero = await self.hero()
		self.assertEqual((hero["xp"], hero["coins"], hero["hp"]), (5, 7, 50))
		self.assertEqual((await self.habit(habit_id))["streak"], 3)
		self.assertEqual(await self.undo(habit_id), ["This button has gone cold."])

	async def test_undo_after_spending_the_coins(self):
		await self.add_hero(coins=45)
		habit_id = await self.add_habit(age=0)
		await self.mark(habit_id)
		await self.tap("buy_1_0")
		self.assertEqual(await self.undo(habit_id), ["What is done cannot be undone."])

	async def test_comeback_heals_once_and_undo_takes_it_back(self):
		await self.add_hero(hp=90)
		first, second = await self.add_habit(), await self.add_habit(title="Run")
		self.assertIn("The flame is low, not gone. +10 HP", (await self.mark(first))[0])
		self.assertNotIn("flame", (await self.mark(second))[0])
		self.assertEqual((await self.hero())["hp"], 100)
		# the second deed keeps the bonus, until it is undone too
		self.assertEqual(await self.undo(first), ["The deed is undone. -20 XP, -12 coins."])
		self.assertEqual(
			await self.undo(second), ["The deed is undone. -20 XP, -12 coins, -10 HP."]
		)
		self.assertEqual((await self.hero())["hp"], 90)

	async def test_undo_and_redo_keep_the_comeback_bonus(self):
		await self.add_hero(hp=50)
		first, second = await self.add_habit(), await self.add_habit(title="Run")
		await self.mark(first)
		await self.mark(second)
		await self.undo(first)
		await self.mark(first)
		self.assertEqual((await self.hero())["hp"], 70)
		# the bonus leaves only with the last mark of the day
		await self.undo(first)
		await self.undo(second)
		self.assertEqual((await self.hero())["hp"], 50)

	async def test_achievement_is_given_once(self):
		await self.add_hero()
		habit_id = await self.add_habit(streak=6)
		await self.add_mark(habit_id, 1)
		self.assertIn("Streak of 7", (await self.mark(habit_id))[0])
		await self.undo(habit_id)
		self.assertNotIn("Achievement", (await self.mark(habit_id))[0])

	async def test_mark_button_under_a_new_habit_is_not_redrawn(self):
		await self.add_hero()
		habit_id = await self.add_habit(age=0)
		await self.mark(habit_id, under="The oath is sworn")
		names = [type(call).__name__ for call in self.telegram.calls]
		self.assertNotIn("EditMessageReplyMarkup", names)

	async def test_today_list(self):
		await self.add_hero()
		self.assertEqual(await self.say("Today"), ["You have sworn no oaths."])
		habit_id = await self.add_habit()
		await self.add_habit(title="Run")
		await self.mark(habit_id)
		self.assertEqual(await self.say("Today"), [TODAY])
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		self.assertEqual([[b.text for b in row] for row in rows], [["✅ Read", "Undo"], ["Run"]])

	async def test_third_level_announces_wider_limits(self):
		await self.add_hero(level=2, xp=195)
		habit_id = await self.add_habit(age=0)
		self.assertIn("Your oaths grow: 31 at once, 10 new a day.", (await self.mark(habit_id))[0])

	async def test_second_level_keeps_the_limits(self):
		await self.add_hero(xp=95)
		habit_id = await self.add_habit(age=0)
		self.assertNotIn("Your oaths grow", (await self.mark(habit_id))[0])
