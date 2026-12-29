import unittest

import game


class RewardTest(unittest.TestCase):
	def test_table_values(self):
		self.assertEqual(game.reward("easy", 1), (10, 5))
		self.assertEqual(game.reward("medium", 1), (20, 10))
		self.assertEqual(game.reward("hard", 1), (35, 15))

	def test_streak_bonus_grows_every_7_days_up_to_50_percent(self):
		xp = [game.reward("easy", streak)[0] for streak in (6, 7, 14, 35, 700)]
		self.assertEqual(xp, [10, 11, 12, 15, 15])

	def test_fraction_is_dropped_once(self):
		self.assertEqual(game.reward("hard", 7), (38, 15))
		self.assertEqual(game.reward("hard", 7, "Mage"), (42, 15))

	def test_classes(self):
		self.assertEqual(game.reward("medium", 1, "Mage"), (22, 10))
		self.assertEqual(game.reward("medium", 1, "Rogue"), (20, 12))
		self.assertEqual(game.reward("medium", 1, "Warrior"), (20, 10))
		self.assertEqual([game.damage(d, "Warrior") for d in game.RULES], [4, 8, 12])
		self.assertEqual([game.damage(d, "Mage") for d in game.RULES], [5, 10, 15])


class HeroTest(unittest.TestCase):
	def test_extra_xp_is_carried_over(self):
		self.assertEqual(game.add_xp(1, 90, 20), (2, 10, True))
		self.assertEqual(game.add_xp(2, 0, 10), (2, 10, False))

	def test_one_gain_can_cross_two_levels(self):
		self.assertEqual(game.add_xp(1, 0, 300), (3, 0, True))

	def test_heal_stops_at_the_maximum(self):
		self.assertEqual(game.heal(50, 30), 80)
		self.assertEqual(game.heal(90, 30), 100)

	def test_damage_and_death(self):
		self.assertEqual(game.take_damage(20, 70, 33, 15), (5, 70, 33, False))
		self.assertEqual(game.take_damage(15, 70, 33, 15), (100, 0, 16, True))

	def test_undo_needs_the_same_level_and_unspent_reward(self):
		log = {"level_up": False, "coins": 10, "xp": 20}
		self.assertTrue(game.can_undo({"coins": 10, "xp": 20}, log))
		self.assertFalse(game.can_undo({"coins": 9, "xp": 20}, log))
		self.assertFalse(game.can_undo({"coins": 10, "xp": 19}, log))
		self.assertFalse(game.can_undo({"coins": 10, "xp": 20}, {**log, "level_up": True}))
