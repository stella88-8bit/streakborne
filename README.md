<p align="center">
  <img src="assets/banner.gif" alt="Streakborne: a burning sword and a bridge under a crescent moon" width="640">
</p>

# Streakborne

**English** · [Русский](README.ru.md)

**Keep the streak. Stay alive.**

A Telegram bot that turns habits into an RPG. Mark your real deeds to earn XP and coins. Miss them and your hero loses health.

```
You:  ✅ Today → Read 10 pages
Bot:  +20 XP, +10 coins, streak 1. Well hunted.
      Achievement earned: First deed

      ... midnight ...
Bot:  Dawn. Yesterday: 1 of 2, -15 HP
```

## Features

- **Habits** with three difficulty levels and daily streaks. Ready-made ones are added in one tap.
- **Hero** with XP, levels, HP and coins, a class (Warrior, Mage or Rogue) and a list of achievements.
- **Midnight judgment.** A missed habit costs HP and breaks its streak. Then the bot sends a report.
- **Gentle return.** Only the first empty day hurts, and coming back heals you.
- **Undo** for a mark made by mistake.
- **Shop** with potions, shields and scrolls.
- **Achievements, statistics, a leaderboard and a daily reminder.**
- **English and Russian.** A new player picks a language first and can change it at any time.

### Buttons

Under the input field, always the same:

```
[          ✅ Today          ]
[ 📋 Habits ]     [ 🧙 Hero  ]
[ 🛒 Shop   ]     [ ❓ Guide ]
```

Buttons under a message act on what the message shows. Hero opens the inventory, statistics, the leaderboard, the reminder and the language; a new purchase can be used at once; archiving a habit asks first. In the guide and the admin panel 📍 marks the open page, on the reminder screen it marks the chosen time.

### Rules

| Difficulty | XP | Coins | HP lost for a miss |
| ---------- | -- | ----- | ------------------ |
| Easy       | 10 | 5     | 5                  |
| Medium     | 20 | 10    | 10                 |
| Hard       | 35 | 15    | 15                 |

- Every full 7 days of a streak add 10% XP, up to 50%.
- The next level needs `100 × level` XP. A new level restores all HP.
- At 0 HP the hero loses all XP and half the coins, but keeps the level.
- You can have 30 active habits and add 9 new ones a day. Both limits grow by one at levels 3, 6, 9 and so on.
- A new day begins at midnight in Dushanbe (UTC+5), for every player.

| Class   | Bonus           |
| ------- | --------------- |
| Warrior | 20% less damage |
| Mage    | 10% more XP     |
| Rogue   | 20% more coins  |

| Item   | Price | Effect                             |
| ------ | ----- | ---------------------------------- |
| Potion | 50    | +30 HP                             |
| Shield | 80    | takes one miss by itself           |
| Scroll | 120   | double XP until the end of the day |

### Commands

| Command                       | What it does                           |
| ----------------------------- | -------------------------------------- |
| `/start`                      | create a hero or open the menu         |
| `/inventory`                  | your items                             |
| `/stats`                      | marks for the last 7 and 30 days       |
| `/top`                        | the ten strongest heroes and your place |
| `/remind`, `/remind 07:30`, `/remind off` | the daily reminder about unfinished habits |
| `/about` (or the Guide button) | every rule and button, page by page    |
| `/help`                       | a short guide                          |
| `/language` (or Hero, then Language) | switch between English and Russian |

Command names stay in Latin letters in both languages, because Telegram allows no others. Their descriptions in the "/" menu are translated. The admin panel is in English.

After a restart the bot tells every player that it is back.

New heroes are reminded at 21:00 while something is left undone. The reminder has the same buttons as Today, so a habit can be marked right there.

The bot fills Telegram's "/" command menu itself when it starts.

The bot works in private chats only. Hero names are visible to other players in `/top`.

### Admin panel

Put your Telegram ID into `ADMIN_IDS` in `.env` (several IDs are separated by commas) and send `/start`. You get two extra buttons, **Admin** and **Reset me**, and a longer "/" menu. For everyone else these commands do not exist.

| Command                             | What it does                                  |
| ----------------------------------- | --------------------------------------------- |
| `/admin` (or the Admin button)      | counters and buttons                          |
| `/players`, `/player ID`            | all players, or one hero with habits and items |
| `/set level\|xp\|hp\|coins N [ID]`  | change a number of a hero                     |
| `/give potion\|shield\|scroll N [ID]` | give items                                    |
| `/wipe ID`                          | erase a player                                |
| `/broadcast TEXT`                   | a message to every player                     |
| `/remindnow`                        | send yourself the reminder now                |
| Reset me button                     | erase your own hero and register again        |

Without `[ID]` a command changes your own hero. Erasing and broadcasting ask for a confirmation first. Changes are written to the log.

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

The bot creates its tables and fills the shop by itself.

## Tests

The rules need nothing but Python:

```bash
python check_game.py
```

The full suite plays through the bot with a fake Telegram and a real database. It erases every table, so it needs its own database with a name that ends in `_test`:

```bash
createdb streakborne_test
TEST_DATABASE_URL=postgresql:///streakborne_test python -m unittest
```

Without `TEST_DATABASE_URL` the database tests are skipped.

## Project layout

| Path                          | Purpose                                                     |
| ----------------------------- | ----------------------------------------------------------- |
| `main.py`                     | entry point: connects the parts                             |
| `config.py`                   | settings from `.env`                                        |
| `game.py`                     | the rules, as pure functions                                |
| `clock.py`                    | what day it is in the game                                  |
| `handlers/`                   | Telegram commands and buttons, one file per screen          |
| `middlewares.py`              | the check that runs before player screens                   |
| `services/`                   | player actions and background work                          |
| `database/`                   | all SQL: `schema.sql`, `seed.sql` and the queries by topic  |
| `keyboards.py`, `callbacks.py` | buttons and the data inside them                            |
| `states.py`, `texts.py`       | form steps and shared replies                               |
| `i18n.py`, `ru.py`            | the two languages and the Russian phrases                   |
| `tests/`                      | automated tests                                             |

New to the code? [ARCHITECTURE.md](ARCHITECTURE.md) follows one tap through the whole project and explains why it is built this way.

## Built with

Python, [aiogram 3](https://docs.aiogram.dev/), PostgreSQL, [asyncpg](https://magicstack.github.io/asyncpg/)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The code and the documentation are released under the [MIT License](LICENSE).

### Artwork and visual style

The artwork is **not** covered by the MIT License. The GIFs and other images of Streakborne, including everything in `assets/`, and the Streakborne visual style are the original work of `stella88-8bit`. All rights reserved.

Please do not copy, edit, redistribute or reuse the artwork, and do not use it or its style for your own project, product or brand, without the author's written permission. If you fork the bot, replace the artwork with your own.
