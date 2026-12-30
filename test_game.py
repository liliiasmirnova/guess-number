import random
import unittest

import game


class FixedRng:
    """Заглушка генератора: всегда возвращает заданное число."""

    def __init__(self, value):
        self.value = value

    def randint(self, a, b):
        return self.value


class DifficultyTests(unittest.TestCase):
    """Требование 1: параметры сложностей."""

    def test_easy_settings(self):
        g = game.Game(1, rng=FixedRng(1))
        self.assertEqual(g.min_number, 1)
        self.assertEqual(g.max_number, 10)
        self.assertEqual(g.attempts_left, 4)

    def test_medium_settings(self):
        g = game.Game(2, rng=FixedRng(1))
        self.assertEqual(g.min_number, 1)
        self.assertEqual(g.max_number, 50)
        self.assertEqual(g.attempts_left, 6)

    def test_hard_settings(self):
        g = game.Game(3, rng=FixedRng(1))
        self.assertEqual(g.min_number, 1)
        self.assertEqual(g.max_number, 100)
        self.assertEqual(g.attempts_left, 7)

    def test_secret_is_within_range(self):
        for difficulty, low, high in ((1, 1, 10), (2, 1, 50), (3, 1, 100)):
            for seed in range(20):
                g = game.Game(difficulty, rng=random.Random(seed))
                self.assertGreaterEqual(g.secret, low)
                self.assertLessEqual(g.secret, high)


class GuessFeedbackTests(unittest.TestCase):
    """Требование 2: «Больше», «Меньше» или «Угадал»."""

    def setUp(self):
        self.game = game.Game(1, rng=FixedRng(5))

    def test_result_words_match_spec(self):
        self.assertEqual(game.RESULT_MORE, "Больше")
        self.assertEqual(game.RESULT_LESS, "Меньше")
        self.assertEqual(game.RESULT_WIN, "Угадал")

    def test_guess_below_secret_says_more(self):
        self.assertEqual(self.game.guess("3"), game.RESULT_MORE)

    def test_guess_above_secret_says_less(self):
        self.assertEqual(self.game.guess("7"), game.RESULT_LESS)

    def test_correct_guess_wins(self):
        self.assertEqual(self.game.guess("5"), game.RESULT_WIN)
        self.assertTrue(self.game.is_over)
        self.assertTrue(self.game.is_won)

    def test_valid_guess_spends_attempt(self):
        self.game.guess("3")
        self.assertEqual(self.game.attempts_left, 3)


class InvalidInputTests(unittest.TestCase):
    """Требование 3: ошибки ввода не тратят попытку."""

    def setUp(self):
        self.game = game.Game(1, rng=FixedRng(5))

    def test_non_numeric_input_is_error(self):
        self.assertEqual(self.game.guess("abc"), game.RESULT_INVALID)
        self.assertEqual(self.game.attempts_left, 4)

    def test_empty_input_is_error(self):
        self.assertEqual(self.game.guess(""), game.RESULT_INVALID)
        self.assertEqual(self.game.attempts_left, 4)

    def test_decimal_input_is_error(self):
        self.assertEqual(self.game.guess("3.5"), game.RESULT_INVALID)
        self.assertEqual(self.game.attempts_left, 4)

    def test_below_range_is_error(self):
        self.assertEqual(self.game.guess("0"), game.RESULT_INVALID)
        self.assertEqual(self.game.attempts_left, 4)

    def test_above_range_is_error(self):
        self.assertEqual(self.game.guess("11"), game.RESULT_INVALID)
        self.assertEqual(self.game.attempts_left, 4)

    def test_invalid_input_does_not_end_game(self):
        for _ in range(10):
            self.game.guess("abc")
        self.assertFalse(self.game.is_over)
        self.assertEqual(self.game.guess("5"), game.RESULT_WIN)


class GameOverTests(unittest.TestCase):
    """Требование 5: когда попытки кончились, доступно загаданное число."""

    def setUp(self):
        self.game = game.Game(1, rng=FixedRng(5))

    def test_initial_state(self):
        self.assertFalse(self.game.is_over)
        self.assertFalse(self.game.is_won)
        self.assertEqual(self.game.attempts_left, 4)

    def test_game_not_over_while_attempts_left(self):
        for _ in range(3):
            self.game.guess("1")
        self.assertFalse(self.game.is_over)
        self.assertFalse(self.game.is_won)
        self.assertEqual(self.game.attempts_left, 1)

    def test_losing_keeps_secret_for_display(self):
        for _ in range(4):
            self.game.guess("1")
        self.assertEqual(self.game.attempts_left, 0)
        self.assertTrue(self.game.is_over)
        self.assertFalse(self.game.is_won)
        self.assertEqual(self.game.secret, 5)

    def test_invalid_inputs_do_not_count_toward_loss(self):
        for _ in range(3):
            self.game.guess("1")
        self.game.guess("abc")
        self.assertFalse(self.game.is_over)
        self.assertEqual(self.game.guess("2"), game.RESULT_MORE)
        self.assertTrue(self.game.is_over)
        self.assertFalse(self.game.is_won)
        self.assertEqual(self.game.secret, 5)


class AfterGameOverTests(unittest.TestCase):
    """Требование 8: после окончания партии guess не меняет attempts_left и is_won."""

    def assert_state_unchanged(self, g, inputs):
        attempts_before = g.attempts_left
        won_before = g.is_won
        for raw in inputs:
            g.guess(raw)
            self.assertEqual(g.attempts_left, attempts_before, f"ввод {raw!r}")
            self.assertEqual(g.is_won, won_before, f"ввод {raw!r}")

    def test_calls_after_win_do_not_change_state(self):
        g = game.Game(1, rng=FixedRng(5))
        self.assertEqual(g.guess("5"), game.RESULT_WIN)
        self.assertTrue(g.is_over)
        self.assertTrue(g.is_won)
        self.assert_state_unchanged(g, ["5", "1", "abc", "11", "0"])

    def test_calls_after_loss_do_not_change_state(self):
        g = game.Game(1, rng=FixedRng(5))
        for _ in range(4):
            g.guess("1")
        self.assertTrue(g.is_over)
        self.assertFalse(g.is_won)
        self.assertEqual(g.attempts_left, 0)
        self.assert_state_unchanged(g, ["5", "1", "abc", "11", "0"])


if __name__ == "__main__":
    unittest.main()
