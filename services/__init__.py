"""What a player can do. Every action that changes the game lives here.

Handlers speak Telegram, repositories speak SQL, and services connect them: they open the
transaction, lock the hero, apply the rules from game.py and save the result.
"""
