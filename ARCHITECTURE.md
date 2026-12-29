# Architecture

**English** · [Русский](ARCHITECTURE.ru.md)

A short tour for anyone who wants to read, change or learn from the code.

## Layers

```mermaid
flowchart TD
    T[Telegram] --> M[middlewares.py]
    M --> H[handlers/]
    H --> S[services/]
    B[services/scheduler.py] --> S
    S --> G[game.py]
    S --> D[database/]
    H -->|reads only| D
    D --> P[(PostgreSQL)]
```

| Layer       | Knows about            | Does not know about     |
| ----------- | ---------------------- | ----------------------- |
| `handlers/` | messages and buttons   | SQL and game rules      |
| `services/` | actions, transactions  | incoming taps and text  |
| `game.py`   | numbers                | everything else         |
| `database/` | SQL                    | rules and Telegram      |

A message the bot sends on its own, such as the reminder, is built in `services/`, with a ready keyboard from `keyboards.py`.

The admin panel is one router (`handlers/admin.py`) with the access check set on the router itself, so no single handler can forget it. Button data can be forged, therefore buttons are checked the same way as commands.

A handler may read data for a screen directly from a repository. Everything that changes the game goes through a service. Registration is the one exception: it is a single `insert`.

## One tap, step by step

The player presses **Read 10 pages** in the Today list.

1. Telegram sends the text hidden in the button: `done_7_2026-12-28`.
2. `callbacks.Done` turns it into `habit_id=7` and a real date. Broken data matches no handler.
3. `HeroMiddleware` checks that the player is registered and that all past days are closed.
4. `handlers/today.py` compares the date with today, then calls `services.deeds.mark`.
5. The service opens a transaction, locks the hero, asks `game.py` for the reward and saves the log, the streak and the hero.
6. The handler turns the returned `Deed` into text and redraws the list.

## Ideas worth knowing

- **Two kinds of buttons.** A button under the input field sends its own text and leads to a place. A button under a message carries data and acts on what that message shows.
- **Old keyboards keep working.** A chat keeps the keyboard it was last given, so handlers accept the former name of a button too (`keyboards.TODAY` and its neighbours).
### Transactions and the row lock

A mark changes three tables. In one transaction they change together or not at all.

That is not enough for two quick taps: both could read 100 coins and both save 110. So an action that reads a hero and then changes it starts with `lock_user`, which runs `select ... for update`. The second tap waits until the first one is saved, and then reads fresh numbers.

### The database is the last line of defence

The primary key `(habit_id, day)` makes a double reward impossible, whatever the code does. `check (coins >= 0)` does the same for debts. The price is checked and paid in a single `update`, so there is no moment in between.

### A refusal is an exception

"Not enough coins" is a normal answer, not a crash. A service raises `Refusal`, the transaction is cancelled, and `handlers/errors.py` shows the text. Without it, every function would return an error and every caller would have to check it.

### Two languages

The English phrase in the code is the key, `ru.py` holds the Russian one, and `tr()` picks by the language of the current player. `LanguageMiddleware` sets it for every update. Messages the bot sends on its own (the reminder and the dawn report) take it from the hero with `speak()`. Values in the database stay English and are translated when shown, so changing the language changes no data.

### Closing a day

`users.checked_day` is the last day already judged. `close_user` moves it forward one day per transaction, so:

- running it twice changes nothing;
- after a week offline the bot catches up day by day;
- a crash in the middle loses only the current day, which is then repeated.

`services/pulse.py` writes down every minute that the bot is running. After a silence of more than five minutes, the days whose midnight fell into it go to `offline_days`, and nobody is judged for them. `close_user` checks the pulse first, so a tap that arrives right after a restart cannot outrun it.

The background job does this at the start of every minute. `HeroMiddleware` does it too, because right after midnight a player may be faster than the job. A mark for a day that is already closed is refused.

### Messages go out after the commit

A message cannot be rolled back. If it were sent inside the transaction and the commit then failed, the player would read about a penalty that never happened.

### Router order

aiogram takes the first handler that matches. `common` is first, so Cancel and `/start` work inside any form. `other` is last, because it matches everything.

### Player input is not trusted

- Values reach SQL only as `$1`, `$2`.
- Every query on a habit also checks its owner.
- `clean_line` removes line breaks and invisible characters from names, because other players see them in `/top`.
- Groups are ignored: anonymous admins there share one Telegram account, and would share one hero.

## Patterns used

| Pattern          | Where                                   | What it gives                              |
| ---------------- | --------------------------------------- | ------------------------------------------ |
| Repository       | `database/*_repo.py`                    | SQL has one home                           |
| Service layer    | `services/`                             | one function is one complete action        |
| Middleware       | `middlewares.py`                        | a common check is written once             |
| Strategy (table) | `EFFECTS` in `services/shop.py`         | a new item needs no new `if`               |
| Data-driven list | `ACHIEVEMENTS` in `services/achievements.py` | a new achievement is one line         |
| Pure core        | `game.py`                               | rules are tested without a database        |

## How to add things

- **An achievement:** one line in `ACHIEVEMENTS`.
- **A usable item:** a row in `seed.sql`, a function in `EFFECTS`, a line in `texts.ITEM_EFFECTS`, and its code in `callbacks.Use` and `keyboards.USABLE`.
- **A command:** a handler in `handlers/`, its router in `handlers/__init__.py`, and a line in `texts.COMMANDS`.
- **A phrase:** write it in English inside `tr()`, then add the Russian one to `ru.py`.
- **A column:** `schema.sql` creates missing tables but never changes existing ones, so an existing database also needs an `alter table`.

## Known limits

- Form steps are kept in memory. After a restart an unfinished form has to be started again.
- Everyone lives in one time zone.
- One process only: Telegram does not allow two copies of a bot to poll at once.
