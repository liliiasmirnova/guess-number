import random
import unittest
from unittest.mock import patch

import main


SECRET = 5


def run_main(inputs):
    """Запускает main.main() с подменёнными input и print.

    inputs — список строк или исключений (EOFError, KeyboardInterrupt).
    Возвращает (список приглашений ввода, весь напечатанный текст).
    """
    remaining = list(inputs)
    prompts = []

    def fake_input(prompt=""):
        prompts.append(prompt)
        if not remaining:
            raise AssertionError("программа запросила ввод, но сценарий закончился")
        value = remaining.pop(0)
        if isinstance(value, BaseException):
            raise value
        return value

    with patch("builtins.input", side_effect=fake_input), \
            patch("builtins.print") as fake_print, \
            patch.object(random.Random, "randint", return_value=SECRET):
        main.main()

    if remaining:
        raise AssertionError(f"программа не запросила все вводы: осталось {remaining!r}")

    output = "\n".join(
        " ".join(str(arg) for arg in call.args)
        for call in fake_print.call_args_list
    )
    return prompts, output


class DifficultyChoiceTests(unittest.TestCase):
    """Требование 4: неверный выбор сложности — повторный запрос."""

    def test_invalid_difficulty_asks_again(self):
        prompts, output = run_main(["0", "abc", "2", "5", "н"])
        difficulty_prompts = [p for p in prompts if "сложност" in p.lower()]
        self.assertEqual(len(difficulty_prompts), 3)
        self.assertIn("Неверный выбор сложности", output)
        self.assertIn("50", output)
        self.assertIn("Угадал", output)


class ShowSecretTests(unittest.TestCase):
    """Требование 5: когда попытки кончились, показывается число."""

    def test_losing_shows_secret(self):
        _prompts, output = run_main(["1", "1", "1", "1", "1", "н"])
        self.assertEqual(output.count("Больше"), 4)
        self.assertIn("Загаданное число: 5", output)
        self.assertNotIn("Угадал", output)


class PlayAgainTests(unittest.TestCase):
    """Требование 6: после игры можно сыграть ещё раз (д/н)."""

    def test_yes_starts_new_game_with_new_difficulty(self):
        prompts, output = run_main(["1", "5", "д", "2", "5", "н"])
        difficulty_prompts = [p for p in prompts if "сложност" in p.lower()]
        self.assertEqual(len(difficulty_prompts), 2)
        self.assertEqual(output.count("Угадал"), 2)
        self.assertIn("50", output)

    def test_no_exits_after_one_game(self):
        _prompts, output = run_main(["3", "5", "н"])
        self.assertEqual(output.count("Угадал"), 1)


class InterruptTests(unittest.TestCase):
    """Требование 7: Ctrl+C и Ctrl+D завершают программу без traceback."""

    def test_ctrl_c_at_difficulty_prompt(self):
        _prompts, output = run_main([KeyboardInterrupt()])
        self.assertNotIn("Traceback", output)

    def test_ctrl_d_at_difficulty_prompt(self):
        _prompts, output = run_main([EOFError()])
        self.assertNotIn("Traceback", output)

    def test_ctrl_c_during_game(self):
        _prompts, output = run_main(["1", KeyboardInterrupt()])
        self.assertNotIn("Traceback", output)

    def test_ctrl_d_during_game(self):
        _prompts, output = run_main(["1", EOFError()])
        self.assertNotIn("Traceback", output)


if __name__ == "__main__":
    unittest.main()
