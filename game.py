import random

RESULT_MORE = "Больше"
RESULT_LESS = "Меньше"
RESULT_WIN = "Угадал"
RESULT_INVALID = "Ошибка"

DIFFICULTIES = {
    1: (1, 10, 4),
    2: (1, 50, 6),
    3: (1, 100, 7),
}


class Game:
    """Одна партия «Угадай число» без ввода и вывода."""

    def __init__(self, difficulty, rng=None):
        low, high, attempts = DIFFICULTIES[difficulty]
        self.min_number = low
        self.max_number = high
        self._rng = rng if rng is not None else random.Random()
        self.secret = self._rng.randint(low, high)
        self.attempts_left = attempts
        self.is_over = False
        self.is_won = False

    def guess(self, raw_input):
        """Проверяет попытку и возвращает результат для показа игроку."""
        if self.is_over:
            return RESULT_INVALID

        try:
            value = int(raw_input)
        except (TypeError, ValueError):
            return RESULT_INVALID

        if value < self.min_number or value > self.max_number:
            return RESULT_INVALID

        self.attempts_left -= 1

        if value == self.secret:
            self.is_won = True
            self.is_over = True
            return RESULT_WIN

        if self.attempts_left == 0:
            self.is_over = True

        if value < self.secret:
            return RESULT_MORE
        return RESULT_LESS
