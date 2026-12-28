# Streakborne

**Keep the streak. Stay alive.**

A Telegram bot that turns habits into an RPG. Mark your real deeds to earn XP and coins. Miss them and your hero loses health.

> **Status: early development.** The project skeleton is in place, but the bot is not playable yet.

## Planned features

- **Habits** with three difficulty levels and daily streaks
- **Hero** with XP, levels, HP and coins
- **Midnight judgment**: missed habits cost HP, and the bot sends a morning report
- **Gentle return**: a break does not keep punishing you
- **Shop**: potions, shields and scrolls

## Stack

Python 3.11+, [aiogram 3](https://docs.aiogram.dev/), PostgreSQL, [asyncpg](https://magicstack.github.io/asyncpg/)

## Getting started

You need Python 3.11+, a running PostgreSQL server and a bot token from [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/stella88-8bit/streakborne.git
cd streakborne
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
createdb habit_db
cp .env.example .env
```

Put your bot token and database URL into `.env`, then start the bot:

```bash
python main.py
```

After the first successful start, run `seed.sql` once to fill the shop:

```bash
psql -d habit_db -f seed.sql
```

## Project layout

| Path                        | Purpose                                       |
| --------------------------- | --------------------------------------------- |
| `main.py`                   | entry point                                   |
| `config.py`                 | settings from `.env`                          |
| `handlers/`                 | Telegram commands and buttons                 |
| `database/`                 | all SQL queries                               |
| `game.py`                   | game rules, with no database or Telegram code |
| `days.py`                   | closing the past day                          |
| `keyboards.py`, `states.py` | buttons and form states                       |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
