"""Test tools: a real dispatcher and a real database, with only the Telegram network faked."""

import logging
import os
import unittest
from datetime import timedelta

from aiogram.client.session.base import BaseSession
from aiogram.types import Update

from clock import today
from database.db import create_tables, get_pool
from main import create_bot, create_dispatcher

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
TABLES = "habit_logs, inventory, achievements, habits, users, pulse, offline_days"

# routers can be attached only once, so all tests share one dispatcher
dispatcher = create_dispatcher()


def days_ago(count):
	return today() - timedelta(days=count)


class FakeTelegram(BaseSession):
	"""Remembers what the bot sends instead of sending it."""

	def __init__(self):
		super().__init__()
		self.calls = []
		# method name -> functions that build the error to raise, one per call
		self.failures = {}

	async def make_request(self, bot, method, timeout=None):  # noqa: ASYNC109 (aiogram names it)
		name = type(method).__name__
		if self.failures.get(name):
			raise self.failures[name].pop(0)(method)
		self.calls.append(method)
		return True

	async def stream_content(self, *args, **kwargs):
		yield b""

	async def close(self):
		pass

	@property
	def texts(self):
		"""Everything the player has read: messages, edited messages and button notes."""
		return [call.text for call in self.calls if getattr(call, "text", None)]


@unittest.skipUnless(TEST_DATABASE_URL, "set TEST_DATABASE_URL to run the database tests")
class BotTestCase(unittest.IsolatedAsyncioTestCase):
	"""Every test starts with an empty database and a new bot."""

	async def asyncSetUp(self):
		# expected warnings would only hide real problems in the output
		logging.disable(logging.CRITICAL)
		self.addCleanup(logging.disable, logging.NOTSET)
		self.pool = await get_pool(TEST_DATABASE_URL)
		self.addAsyncCleanup(self.pool.close)
		# the tests erase every table, so never let them near a real database
		name = await self.value("select current_database()")
		if not name.endswith("_test"):
			self.fail(f'the test database name must end with "_test", got "{name}"')
		async with self.pool.acquire() as conn:
			await create_tables(conn)
			await conn.execute(f"truncate {TABLES} restart identity")
		dispatcher.storage.storage.clear()
		self.telegram = FakeTelegram()
		self.bot = create_bot("123456:test", self.telegram)

	async def query(self, sql, *args):
		async with self.pool.acquire() as conn:
			return await conn.fetch(sql, *args)

	async def value(self, sql, *args):
		async with self.pool.acquire() as conn:
			return await conn.fetchval(sql, *args)

	async def feed(self, **update):
		self.telegram.calls.clear()
		await dispatcher.feed_update(self.bot, Update(update_id=1, **update), pool=self.pool)
		return self.telegram.texts

	def message(self, text, user_id=1, chat=None):
		return {
			"message_id": 1,
			"date": 1,
			"chat": chat or {"id": user_id, "type": "private"},
			"from": {"id": user_id, "is_bot": False, "first_name": "Player"},
			"text": text,
		}

	async def say(self, text, user_id=1, chat=None):
		"""Send a message. Return the texts of the answers."""
		return await self.feed(message=self.message(text, user_id, chat))

	async def tap(self, data, user_id=1, under="any message"):
		"""Press an inline button. Return the texts of the answers."""
		message = self.message(under, user_id)
		return await self.feed(
			callback_query={
				"id": "1",
				"from": message["from"],
				"chat_instance": "1",
				"data": data,
				"message": message,
			}
		)

	async def add_hero(self, user_id=1, checked=1, **columns):
		"""A hero of the plainest class, whose last closed day was "checked" days ago."""
		values = {
			"telegram_id": user_id,
			"name": f"Hero{user_id}",
			"hero_class": "Rogue",
			"checked_day": days_ago(checked),
			**columns,
		}
		marks = ", ".join(f"${number}" for number in range(1, len(values) + 1))
		await self.query(
			f"insert into users ({', '.join(values)}) values ({marks})", *values.values()
		)

	async def add_habit(self, difficulty="medium", age=30, streak=0, user_id=1, title="Read"):
		return await self.value(
			"""
			insert into habits (user_id, title, difficulty, streak, created_day)
			values ($1, $2, $3, $4, $5)
			returning id
			""",
			user_id,
			title,
			difficulty,
			streak,
			days_ago(age),
		)

	async def add_mark(self, habit_id, age):
		await self.query(
			"insert into habit_logs (habit_id, day, xp, coins) values ($1, $2, 1, 1)",
			habit_id,
			days_ago(age),
		)

	async def give(self, code, quantity=1, user_id=1):
		await self.query(
			"insert into inventory select $1, id, $2 from items where code = $3",
			user_id,
			quantity,
			code,
		)

	async def hero(self, user_id=1):
		rows = await self.query("select * from users where telegram_id = $1", user_id)
		return rows[0]

	async def habit(self, habit_id):
		rows = await self.query("select * from habits where id = $1", habit_id)
		return rows[0]

	async def left(self, code):
		"""How many of this item player 1 has."""
		return await self.value(
			"""
			select v.quantity from inventory v join items i on i.id = v.item_id
			where v.user_id = 1 and i.code = $1
			""",
			code,
		)
