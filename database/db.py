# КВЕСТ 1. Пул и таблицы (Лекция 4, слайды 17-18). ТЗ, раздел 3.
import asyncpg

from config import DATABASE_URL


async def get_pool():
	return await asyncpg.create_pool(DATABASE_URL)


async def create_tables(conn):
	# Первая таблица готова: это образец.
	await conn.execute('''
		create table if not exists users(
			telegram_id bigint primary key,
			name varchar(30) not null,
			hero_class varchar(10) not null default 'Warrior' check (hero_class in ('Warrior', 'Mage', 'Rogue')),
			level int not null default 1 check (level >= 1),
			xp int not null default 0 check (xp >= 0),
			hp int not null default 100 check (hp between 0 and 100),
			coins int not null default 0 check (coins >= 0),
			checked_day date not null,
			double_day date,
			remind_at time,
			reminded_day date
		)
	''')
	# TODO: habits, habit_logs, items, inventory, achievements (таблица в ТЗ)
	# Подумай: в каком порядке их создавать из-за references?
