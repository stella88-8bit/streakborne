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
- **Hero** with XP, levels, HP, coins, a class and achievements.
- **Midnight judgment.** A missed habit costs HP and breaks its streak. Then the bot sends a report.
- **Gentle return.** Coming back after a lost day is never punished, and a longer absence heals you.
- **No blame for downtime.** A day whose midnight the bot slept through costs nothing.
- **Shop** with potions, shields and scrolls.
- **Statistics, a leaderboard and a daily reminder.**
- **Undo** for a mark made by mistake.
- **English and Russian.**

## How to play

### First start

1. Send `/start` and choose a language.
2. Name your hunter (1-30 characters).
3. Choose a class. It is chosen once.
4. Take your first habit: a ready one, or your own.

**Cancel** leaves any question you do not want to answer.

### Habits

The bot calls them oaths. Open **📋 Habits** to see them with their difficulty and streak.

- **Ready-made:** Read 10 pages (medium), Walk 20 minutes (medium), Drink water (easy). They are offered right after the hero is created.
- **Your own:** *Add habit*, a title of up to 50 characters, then Easy, Medium or Hard.
- **Archive:** removes a habit from the list and asks first. Its current streak is lost, its history stays in the database.
- **Limits:** 30 active habits and 9 new ones a day. Both grow by one at levels 3, 6, 9 and so on.

### Today

**✅ Today** lists your habits. Tap one to mark it done: you get XP and coins, and its streak grows. Each habit counts once a day.

**Undo** takes back the XP, the coins, the streak step and any healing the mark gave. It is closed if the mark brought a new level, or if the XP or coins it gave are already gone. Achievements are never taken back.

The buttons of a list work until midnight of the day it was made for.

### Hero

**🧙 Hero** shows the name, level, class, XP, HP, coins, best streak, habit limits and achievements. Its buttons open the inventory, statistics, the leaderboard, the reminder and the language.

## Rules

### Rewards

| Difficulty | XP | Coins | HP lost for a miss |
| ---------- | -- | ----- | ------------------ |
| Easy       | 10 | 5     | 5                  |
| Medium     | 20 | 10    | 10                 |
| Hard       | 35 | 15    | 15                 |

- Every full 7 days of a streak add 10% XP, up to 50%. Coins do not grow with the streak.
- The next level needs `100 × level` XP. Extra XP carries over, and a new level restores all HP.
- HP is never above 100.

| Class   | Bonus           |
| ------- | --------------- |
| Warrior | 20% less damage |
| Mage    | 10% more XP     |
| Rogue   | 20% more coins  |

### Midnight

A new day begins at midnight in Dushanbe (UTC+5), for every player. The bot then judges the day that ended and sends the dawn report.

- Each missed habit costs HP and resets its streak. A habit created that day cannot be missed yet.
- A shield in the inventory takes one miss by itself: no HP is lost and the streak stays.
- The day after a fully empty one costs no HP, even if only some habits are done. Missed streaks still reset, unless a shield saves them.
- The first mark after two empty days gives +20 HP.
- If the bot was off or its computer asleep at midnight, nobody is judged for that day.
- At 0 HP the hero loses all XP and half the coins, keeps the level and rises with 100 HP.

### Shop

| Item   | Price | Effect                                  |
| ------ | ----- | --------------------------------------- |
| Potion | 50    | +30 HP                                  |
| Shield | 80    | takes one miss by itself                |
| Scroll | 120   | double XP until the end of the day      |

One button buys one item, so an impatient second tap does not buy twice. Potions and scrolls are used from the inventory or right after buying. A potion at full HP, or a second scroll on the same day, is refused and not spent.

### Achievements

| Achievement   | Earned for                     |
| ------------- | ------------------------------ |
| First deed    | the first mark                 |
| Streak of 7   | 7 days in a row on one habit   |
| Streak of 30  | 30 days in a row on one habit  |
| Level 5       | reaching level 5               |
| 100 deeds     | 100 marks                      |

## Statistics, leaderboard and reminder

- **Statistics** (`/stats`): for every active habit, how many times it was done in the last 7 and 30 days.
- **Leaderboard** (`/top`): the ten strongest heroes by level and XP, and your own place. Hero names are visible to other players here.
- **Reminder:** new heroes are called at 21:00 if something is still unfinished. Pick 09:00, 18:00, 21:00 or *Off* on the reminder screen, or set any time with `/remind 07:30`. A time that has already passed starts tomorrow. The reminder lists what is left, with the streaks at stake, and has the same buttons as Today.

## Buttons and commands

Under the input field, always the same:

```
[          ✅ Today          ]
[ 📋 Habits ]     [ 🧙 Hero  ]
[ 🛒 Shop   ]     [ ❓ Guide ]
```

Buttons under a message act on what the message shows. In the guide and the admin panel 📍 marks the open page, on the reminder screen it marks the chosen time.

| Command                                   | What it does                                  |
| ----------------------------------------- | --------------------------------------------- |
| `/start`                                  | create a hero or open the menu                |
| `/about` (or the Guide button)            | every rule and button, page by page           |
| `/help`                                   | a short guide                                 |
| `/inventory`                              | your items                                    |
| `/stats`                                  | marks for the last 7 and 30 days              |
| `/top`                                    | the ten strongest heroes and your place       |
| `/remind`, `/remind 07:30`, `/remind off` | the daily reminder                            |
| `/language` (or Hero, then Language)      | switch between English and Russian            |

The bot fills Telegram's "/" menu itself. Command names stay in Latin letters in both languages, because Telegram allows no others; their descriptions are translated.

The bot works in private chats only.

## Admin panel

Put your Telegram ID into `ADMIN_IDS` in `.env` (several IDs are separated by commas) and send `/start`. You get two extra buttons, **Admin** and **Reset me**, and a longer "/" menu. For everyone else these commands do not exist. The panel is in English.

| Command                               | What it does                                   |
| ------------------------------------- | ---------------------------------------------- |
| `/admin` (or the Admin button)        | counters and buttons                           |
| `/players`, `/player ID`              | up to 50 players, or one hero with habits and items |
| `/set level\|xp\|hp\|coins N [ID]`    | change a number of a hero                      |
| `/give potion\|shield\|scroll N [ID]`  | give 1-99 items                                |
| `/wipe ID`                            | erase a player                                 |
| `/broadcast TEXT`                     | a message to every player, up to 1000 characters |
| `/remindnow`                          | send yourself the reminder now                 |
| Reset me button                       | erase your own hero and register again         |

Without `[ID]`, `/player`, `/set` and `/give` act on your own hero. Erasing and broadcasting ask for a confirmation first. Changes are written to the log.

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

| Variable       | Required | What it is                                        |
| -------------- | -------- | ------------------------------------------------- |
| `BOT_TOKEN`    | yes      | the token from @BotFather                         |
| `DATABASE_URL` | yes      | for example `postgresql:///habit_db`              |
| `ADMIN_IDS`    | no       | Telegram IDs for the admin panel, comma separated |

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
| `middlewares.py`              | the player's language and checks before screens             |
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
