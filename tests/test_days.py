import asyncio
import unittest
from datetime import datetime, time
from unittest.mock import patch

from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter

import clock
from clock import GAME_ZONE
from services import reminders, scheduler
from services.days import close_days
from services.reminders import send_reminders
from tests.support import BotTestCase, days_ago


def blocked(method):
	return TelegramForbiddenError(method=method, message="bot was blocked by the user")


def slow_down(method):
	return TelegramRetryAfter(method=method, message="too many requests", retry_after=0)


class CloseDaysTest(BotTestCase):
	async def close(self):
		self.telegram.calls.clear()
		await close_days(self.bot, self.pool)
		return self.telegram.texts

	async def test_miss_hurts_and_breaks_the_streak(self):
		await self.add_hero(checked=2)
		kept = await self.add_habit("easy", streak=3)
		missed = await self.add_habit("hard", streak=5)
		await self.add_mark(kept, 2)
		await self.add_mark(kept, 1)
		self.assertEqual(await self.close(), ["Dawn. Yesterday: 1 of 2, -15 HP"])
		self.assertEqual((await self.hero())["hp"], 85)
		self.assertEqual((await self.habit(kept))["streak"], 3)
		habit = await self.habit(missed)
		self.assertEqual((habit["streak"], habit["best_streak"]), (0, 5))

	async def test_a_day_is_closed_only_once(self):
		await self.add_hero(checked=2)
		kept = await self.add_habit("easy")
		await self.add_mark(kept, 2)
		await self.add_mark(kept, 1)
		await self.add_habit("hard")
		await asyncio.gather(*(close_days(self.bot, self.pool) for _ in range(5)))
		await close_days(self.bot, self.pool)
		self.assertEqual((await self.hero())["hp"], 85)
		self.assertEqual(len(self.telegram.texts), 1)

	async def test_warrior_loses_less(self):
		await self.add_hero(checked=2, hero_class="Warrior")
		await self.add_mark(await self.add_habit(), 2)
		await self.close()
		self.assertEqual((await self.hero())["hp"], 92)

	async def test_shield(self):
		await self.add_hero(checked=2)
		await self.give("shield")
		habit_id = await self.add_habit(streak=4)
		await self.add_mark(habit_id, 2)
		self.assertEqual(
			await self.close(), ["Dawn. Yesterday: 0 of 1, -0 HP", "Your shield took the blow."]
		)
		self.assertEqual((await self.hero())["hp"], 100)
		self.assertEqual((await self.habit(habit_id))["streak"], 4)
		self.assertEqual(await self.left("shield"), 0)

	async def test_only_the_first_empty_day_hurts(self):
		await self.add_hero(checked=6)
		await self.give("shield", 0)
		await self.add_mark(await self.add_habit(), 6)
		self.assertEqual(await self.close(), ["Dawn. Yesterday: 0 of 1, -10 HP"])
		hero = await self.hero()
		self.assertEqual((hero["hp"], hero["checked_day"]), (90, days_ago(1)))

	async def test_sleepy_day_does_not_waste_a_shield(self):
		await self.add_hero(checked=2)
		await self.give("shield")
		await self.add_habit(streak=0)
		self.assertEqual(await self.close(), [])
		self.assertEqual(await self.left("shield"), 1)

	async def test_death(self):
		await self.add_hero(checked=2, hp=10, xp=50, coins=33, level=3)
		await self.add_mark(await self.add_habit(), 2)
		self.assertEqual(
			await self.close(),
			["Dawn. Yesterday: 0 of 1, -10 HP", "Your flame has gone out. Rise again, hunter."],
		)
		hero = await self.hero()
		self.assertEqual((hero["level"], hero["xp"], hero["hp"], hero["coins"]), (3, 0, 100, 16))

	async def test_new_habit_is_not_punished(self):
		await self.add_hero(checked=2)
		await self.add_habit(age=1)
		self.assertEqual(await self.close(), [])
		self.assertEqual((await self.hero())["hp"], 100)

	async def test_blocked_player_does_not_stop_the_others(self):
		for user_id in (1, 2):
			await self.add_hero(user_id, checked=2)
			await self.add_mark(await self.add_habit(user_id=user_id), 2)
		self.telegram.failures["SendMessage"] = [blocked]
		self.assertEqual(len(await self.close()), 1)
		self.assertEqual([(await self.hero(i))["hp"] for i in (1, 2)], [90, 90])

	async def test_report_is_sent_again_after_a_flood_wait(self):
		await self.add_hero(checked=2)
		await self.add_mark(await self.add_habit(), 2)
		self.telegram.failures["SendMessage"] = [slow_down]
		self.assertEqual(await self.close(), ["Dawn. Yesterday: 0 of 1, -10 HP"])

	async def test_penalty_comes_before_the_first_action_of_the_day(self):
		await self.add_hero(checked=2, hp=60)
		habit_id = await self.add_habit(streak=4)
		await self.add_mark(habit_id, 2)
		texts = await self.tap(f"done_{habit_id}_{days_ago(0)}")
		self.assertEqual(texts[0], "Dawn. Yesterday: 0 of 1, -10 HP")
		self.assertIn("streak 1.", texts[1])

	async def test_hero_screen_is_up_to_date_right_after_midnight(self):
		await self.add_hero(checked=2)
		await self.add_mark(await self.add_habit(), 2)
		self.assertIn("HP: 90/100", (await self.say("Hero"))[1])


class RemindersTest(BotTestCase):
	async def asyncSetUp(self):
		await super().asyncSetUp()
		for user_id in (1, 2):
			await self.add_hero(user_id)
			await self.add_habit(user_id=user_id)

	async def remind(self):
		self.telegram.calls.clear()
		await send_reminders(self.bot, self.pool)
		return self.telegram.texts

	async def test_command(self):
		self.assertEqual(await self.say("/remind 23:59"), ["I will call you at 23:59."])
		self.assertIn("Daily call: 23:59.", (await self.say("/remind"))[0])
		self.assertEqual(await self.say("/remind 25:00"), ["Use /remind 09:00 or /remind off."])
		self.assertEqual(await self.say("/remind OFF"), ["I will stay silent."])
		self.assertIsNone((await self.hero())["remind_at"])

	async def test_passed_time_starts_tomorrow(self):
		await self.say("/remind 00:00")
		self.assertEqual(await self.remind(), [])

	async def test_once_a_day_and_only_unfinished(self):
		await self.query("update users set remind_at = '00:00' where telegram_id = 1")
		await self.add_mark(await self.add_habit(title="Run"), 0)
		self.assertEqual(await self.remind(), ["The candle flickers. Unfinished:\nRead"])
		self.assertEqual(await self.remind(), [])

	async def test_one_failure_does_not_cancel_the_others(self):
		await self.query("update users set remind_at = '00:00'")
		real, calls = reminders.get_today, []

		async def fails_once(*args):
			calls.append(args)
			if len(calls) == 1:
				raise RuntimeError("database hiccup")
			return await real(*args)

		with patch.object(reminders, "get_today", fails_once):
			self.assertEqual(len(await self.remind()), 1)

	async def test_reminder_has_buttons_and_names_the_streak(self):
		await self.query("update users set remind_at = '00:00' where telegram_id = 1")
		await self.add_habit(title="Run", streak=5)
		self.assertEqual(
			await self.remind(), ["The candle flickers. Unfinished:\nRead\nRun (streak 5)"]
		)
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		self.assertEqual([[b.text for b in row] for row in rows], [["Read"], ["Run"]])

	async def test_mark_from_the_reminder_redraws_it(self):
		await self.query("update users set remind_at = '00:00' where telegram_id = 1")
		await self.remind()
		sent = self.telegram.calls[0]
		button = sent.reply_markup.inline_keyboard[0][0]
		replies = await self.tap(button.callback_data, under=sent.text)
		self.assertIn("Well hunted.", replies[0])
		redrawn = [c for c in self.telegram.calls if type(c).__name__ == "EditMessageReplyMarkup"]
		self.assertEqual(redrawn[0].reply_markup.inline_keyboard[0][0].text, "✅ Read")


class DowntimeTest(BotTestCase):
	async def run_jobs(self, days_back, hour=12, minute=0):
		"""Run the background jobs as they run at that moment."""
		moment = datetime.combine(days_ago(days_back), time(hour, minute), GAME_ZONE)
		self.telegram.calls.clear()
		with patch.object(clock, "now", lambda: moment):
			for job in scheduler.JOBS:
				await job(self.bot, self.pool)
		return self.telegram.texts

	async def test_no_penalty_for_days_the_bot_was_off(self):
		await self.add_hero(checked=4)
		habit_id = await self.add_habit(streak=5)
		await self.run_jobs(3)
		self.assertEqual(await self.run_jobs(0, hour=0, minute=30), [])
		hero = await self.hero()
		self.assertEqual((hero["hp"], hero["checked_day"]), (100, days_ago(1)))
		self.assertEqual((await self.habit(habit_id))["streak"], 5)

	async def test_a_short_restart_at_midnight_is_not_downtime(self):
		await self.add_hero(checked=2)
		await self.add_mark(await self.add_habit(), 2)
		await self.run_jobs(1, hour=23, minute=59)
		self.assertEqual(await self.run_jobs(0, hour=0), ["Dawn. Yesterday: 0 of 1, -10 HP"])

	async def test_a_tap_made_before_the_jobs_is_not_punished_either(self):
		await self.add_hero(checked=3)
		habit_id = await self.add_habit(streak=4)
		await self.add_mark(habit_id, 3)
		await self.run_jobs(2)
		texts = await self.tap(f"done_{habit_id}_{days_ago(0)}")
		self.assertIn("streak 5.", texts[0])
		self.assertEqual((await self.hero())["hp"], 100)

	async def test_downtime_is_not_an_absence_to_return_from(self):
		await self.add_hero(checked=4, hp=50)
		habit_id = await self.add_habit()
		await self.add_mark(habit_id, 3)
		await self.run_jobs(3)
		texts = await self.tap(f"done_{habit_id}_{days_ago(0)}")
		self.assertNotIn("flame", texts[0])
		self.assertEqual((await self.hero())["hp"], 50)

	async def test_a_day_the_bot_was_off_does_not_soften_the_next_one(self):
		await self.add_hero(checked=3)
		await self.add_mark(await self.add_habit(), 3)
		await self.run_jobs(2, hour=22)
		await self.run_jobs(1, hour=8)
		await self.run_jobs(1, hour=23, minute=59)
		self.assertEqual(await self.run_jobs(0, hour=0), ["Dawn. Yesterday: 0 of 1, -10 HP"])


class GentleDayTest(BotTestCase):
	async def close(self):
		self.telegram.calls.clear()
		await close_days(self.bot, self.pool)
		return self.telegram.texts

	async def test_coming_back_with_one_deed_is_not_punished(self):
		await self.add_hero(checked=2, hp=50)
		habits = [await self.add_habit(title=f"Deed {n}") for n in range(5)]
		await self.add_mark(habits[0], 1)
		self.assertEqual(await self.close(), ["Dawn. Yesterday: 1 of 5, -0 HP"])
		self.assertEqual((await self.hero())["hp"], 50)

	async def test_a_shield_in_the_bag_saves_the_streak_on_the_second_empty_day(self):
		await self.add_hero(checked=3)
		await self.give("shield", 2)
		habit_id = await self.add_habit(streak=30)
		await self.add_mark(habit_id, 3)
		self.assertEqual(
			await self.close(),
			[
				"Dawn. Yesterday: 0 of 1, -0 HP",
				"Your shield took the blow.",
				"Your shield took the blow.",
			],
		)
		self.assertEqual((await self.habit(habit_id))["streak"], 30)
		self.assertEqual(await self.left("shield"), 0)


class SchedulerTest(unittest.IsolatedAsyncioTestCase):
	async def test_the_jobs_run_at_the_start_of_every_minute(self):
		naps = []

		async def nap(seconds):
			naps.append(seconds)
			raise asyncio.CancelledError

		moment = datetime.combine(days_ago(0), time(23, 58, 59, 900_000), GAME_ZONE)
		with (
			patch.object(scheduler, "JOBS", ()),
			patch.object(clock, "now", lambda: moment),
			patch.object(scheduler.asyncio, "sleep", nap),
			self.assertRaises(asyncio.CancelledError),
		):
			await scheduler.run_forever(None, None)
		self.assertAlmostEqual(naps[0], 0.1, places=3)
