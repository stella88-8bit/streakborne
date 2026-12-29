# Contributing

**English** · [Русский](CONTRIBUTING.ru.md)

Thanks for your interest in Streakborne. For anything bigger than a small fix, please open an issue first so we can agree on the idea.

## Setup

Follow [Getting started](README.md#getting-started) in the README, then read [ARCHITECTURE.md](ARCHITECTURE.md). It explains where new code belongs.

## Code rules

- SQL lives only in `database/`. Pass values as `$1`, `$2`, never through f-strings or `+`.
- `game.py` holds pure game rules: no database, no aiogram and no clock.
- Code that reads a hero and then changes it belongs in `services/`, in a transaction that starts with `lock_user`.
- Indent with tabs and write SQL keywords in lowercase.
- Comments explain why, not what.
- A phrase for a player goes through `tr()` or `N_()` and gets its Russian version in `ru.py`. A test fails if one is missing.
- Never commit `.env`, tokens or passwords.

## Before a pull request

Run the [tests](README.md#tests), then the formatter and the linter. [Ruff](https://docs.astral.sh/ruff/) reads its settings from `pyproject.toml`:

```bash
ruff format .
ruff check .
```

- Add a test for a fixed bug or a new rule.
- Keep one change per pull request.
- Say what changed, why, and how you checked it.
- By contributing you agree that your work is released under the [MIT License](LICENSE).
