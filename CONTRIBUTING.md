# Contributing

Thanks for your interest in Streakborne. The core is still being built, so please open an issue before you start on a pull request.

## Setup

Follow [Getting started](README.md#getting-started) in the README.

## Code rules

- SQL lives only in `database/`. Pass values as `$1`, `$2`, never through f-strings or `+`.
- `game.py` holds pure game rules: no database and no aiogram imports.
- Indent with tabs and write SQL keywords in lowercase.
- Never commit `.env`, tokens or passwords.

## Pull requests

- Keep one change per pull request.
- Say what changed, why, and how you checked it.
- By contributing you agree that your work is released under the [MIT License](LICENSE).
