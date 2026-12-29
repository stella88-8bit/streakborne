import asyncio

from tests.support import BotTestCase, days_ago


class HabitsTest(BotTestCase):
	async def asyncSetUp(self):
		await super().asyncSetUp()
		await self.add_hero()

	async def test_ready_habit_in_one_tap(self):
		self.assertEqual(
			await self.tap("ready_read"),
			["The oath is sworn: Read 10 pages. Already done? Mark it."],
		)
		self.assertEqual(await self.tap("ready_read"), ["This oath is already sworn."])

	async def test_own_habit(self):
		await self.tap("ready_own")
		self.assertEqual(await self.say("/stats"), ["Answer the question above or press Cancel."])
		self.assertEqual(await self.say("x" * 51), ["An oath must be 1-50 characters. Try again."])
		self.assertEqual(await self.say(" Run \n fast "), ["How heavy is this oath?"])
		self.assertEqual(await self.tap("diff_hard"), ["The oath is sworn: Run fast."])
		self.assertEqual(await self.tap("diff_hard"), ["This button has gone cold."])
		self.assertEqual(await self.value("select count(*) from habits"), 1)
		self.assertEqual(await self.say("My habits"), ["Your oaths:\nRun fast (hard), streak 0"])

	async def test_three_new_habits_a_day_even_with_quick_taps(self):
		await self.add_habit(age=0, title="A")
		await self.add_habit(age=0, title="B")
		await asyncio.gather(*(self.tap(f"ready_{c}") for c in ("read", "walk", "water")))
		self.assertEqual(await self.value("select count(*) from habits"), 3)
		self.assertEqual(await self.tap("add_habit"), ["No more than 3 new oaths in one day."])

	async def test_archiving_does_not_reset_the_daily_limit(self):
		for title in "ABC":
			await self.tap(f"arch_{await self.add_habit(age=0, title=title)}")
		self.assertEqual(await self.tap("ready_read"), ["No more than 3 new oaths in one day."])

	async def test_ten_active_habits(self):
		for number in range(10):
			await self.add_habit(title=str(number))
		self.assertEqual(await self.tap("add_habit"), ["You already carry 10 oaths."])

	async def test_limit_reached_during_the_form_returns_the_menu(self):
		await self.tap("add_habit")
		await self.say("Run")
		for number in range(10):
			await self.add_habit(title=str(number))
		self.assertEqual(await self.tap("diff_easy"), ["You already carry 10 oaths."])
		self.assertIsNotNone(self.telegram.calls[0].reply_markup.keyboard)

	async def test_archive_keeps_the_record_and_drops_the_streak(self):
		habit_id = await self.add_habit(streak=5)
		self.assertEqual(
			await self.tap(f"arch_{habit_id}"),
			["You have sworn no oaths.", "The oath is released."],
		)
		habit = await self.habit(habit_id)
		self.assertEqual((habit["is_active"], habit["streak"], habit["best_streak"]), (False, 0, 5))

	async def test_other_players_habit_cannot_be_touched(self):
		await self.add_hero(2)
		habit_id = await self.add_habit(user_id=2)
		for data in (
			f"arch_{habit_id}",
			f"done_{habit_id}_{days_ago(0)}",
			f"undo_{habit_id}_{days_ago(0)}",
		):
			self.assertEqual(await self.tap(data), ["This oath is not yours to touch."], data)
		self.assertTrue((await self.habit(habit_id))["is_active"])
