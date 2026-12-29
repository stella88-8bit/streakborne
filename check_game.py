"""A quick check of the main rules, with no test tools. Run: python check_game.py"""

from game import add_xp, damage, habit_limits, reward

assert reward("medium", 1) == (20, 10)
assert reward("hard", 7) == (38, 15)
assert reward("easy", 35) == (15, 5)
assert damage("easy") == 5
assert add_xp(1, 90, 20) == (2, 10, True)
assert add_xp(2, 0, 10) == (2, 10, False)
assert habit_limits(2) == (30, 9)
assert habit_limits(6) == (32, 11)
print("OK")
