-- All tables. Runs on every start: "if not exists" keeps the data that is already there.
-- It does not change an existing table, so a new column needs its own "alter table".
-- Order matters: a table must exist before another one can reference it.

create table if not exists users(
	telegram_id bigint primary key,
	name varchar(30) not null,
	hero_class varchar(10) not null default 'Warrior' check (hero_class in ('Warrior', 'Mage', 'Rogue')),
	level int not null default 1 check (level >= 1),
	xp int not null default 0 check (xp >= 0),
	hp int not null default 100 check (hp between 0 and 100),
	coins int not null default 0 check (coins >= 0),
	-- the last day whose penalties are already counted
	checked_day date not null,
	-- the day on which a scroll doubles XP
	double_day date,
	remind_at time,
	-- the last day a reminder was sent
	reminded_day date
);

-- added later, so it needs its own "alter table" for databases that already exist
alter table users add column if not exists
	language varchar(2) not null default 'en' check (language in ('en', 'ru'));

create table if not exists habits(
	id serial primary key,
	user_id bigint not null references users(telegram_id),
	title varchar(50) not null,
	difficulty varchar(6) not null check (difficulty in ('easy', 'medium', 'hard')),
	streak int not null default 0 check (streak >= 0),
	best_streak int not null default 0 check (best_streak >= 0),
	-- habits are archived, never deleted: their logs still count
	is_active boolean not null default true,
	created_day date not null
);

-- Postgres does not index foreign keys by itself, and almost every query looks habits up by owner.
create index if not exists habits_user_id_idx on habits(user_id);

-- One row is one mark. It remembers exactly what it gave, so Undo can take the same amount back.
create table if not exists habit_logs(
	habit_id int not null references habits(id),
	day date not null,
	xp int not null,
	coins int not null,
	level_up boolean not null default false,
	hp int not null default 0 check (hp >= 0),
	-- only one mark per habit per day, even after a double tap
	primary key (habit_id, day)
);

create table if not exists items(
	id serial primary key,
	code varchar(20) not null unique,
	title varchar(50) not null,
	price int not null check (price > 0)
);

create table if not exists inventory(
	user_id bigint not null references users(telegram_id),
	item_id int not null references items(id),
	quantity int not null default 0 check (quantity >= 0),
	primary key (user_id, item_id)
);

create table if not exists achievements(
	user_id bigint not null references users(telegram_id),
	code varchar(20) not null,
	got_at timestamp not null default now(),
	primary key (user_id, code)
);

-- One row: the last moment the bot was known to be running.
create table if not exists pulse(
	id int primary key check (id = 1),
	seen_at timestamptz not null
);

-- Days whose midnight the bot slept through. Nobody is judged for them.
create table if not exists offline_days(
	day date primary key
);
