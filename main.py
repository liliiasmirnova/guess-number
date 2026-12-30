import game


def ask_difficulty():
    """Спрашивает сложность, пока игрок не введёт 1, 2 или 3."""
    while True:
        raw = input("Выберите сложность (1 — 1–10, 2 — 1–50, 3 — 1–100): ")
        raw = raw.strip()
        if raw in ("1", "2", "3"):
            return int(raw)
        print("Неверный выбор сложности. Введите 1, 2 или 3.")


def play_game(difficulty):
    """Проводит одну партию до победы или конца попыток."""
    g = game.Game(difficulty)
    print(f"Загадано число от {g.min_number} до {g.max_number}. Попыток: {g.attempts_left}.")

    while not g.is_over:
        raw = input("Ваша попытка: ")
        result = g.guess(raw)
        if result == game.RESULT_INVALID:
            print(f"Ошибка ввода. Введите целое число от {g.min_number} до {g.max_number}.")
        else:
            print(result)

    if not g.is_won:
        print(f"Попытки кончились. Загаданное число: {g.secret}")


def ask_play_again():
    """Спрашивает «д/н» и возвращает True, если играем ещё раз."""
    while True:
        answer = input("Сыграть ещё раз? (д/н): ").strip().lower()
        if answer == "д":
            return True
        if answer == "н":
            return False
        print("Введите «д» или «н».")


def main():
    try:
        while True:
            difficulty = ask_difficulty()
            play_game(difficulty)
            if not ask_play_again():
                break
    except (KeyboardInterrupt, EOFError):
        print()


if __name__ == "__main__":
    main()
