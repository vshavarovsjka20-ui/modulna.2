"""МКР. Завдання 08: Безпечний розбір чисел."""
import math
import re


class ParseError(Exception):
    """Помилка розбору числа."""


def parse_one(text: str) -> float:
    """Реалізуйте за умовою завдання."""
    if not isinstance(text, str):
        raise ParseError(f"Очікується рядок: {text}")

    cleaned = text.strip()
    if not cleaned:
        raise ParseError(f"Некоректне число: {text}")

    # Прибираємо пробіли розділювачів розрядів (звичайні та нерозривні)
    compact = re.sub(r"[\s\u00a0\u202f]+", "", cleaned)

    # Підкреслення всередині числа в Python float('1_000') дозволені, але в тексті це помилка
    if "_" in compact:
        raise ParseError(f"Некоректне число: {text}")

    # Підтримка десяткової коми (якщо немає крапки)
    if "," in compact and "." not in compact:
        if compact.count(",") > 1:
            raise ParseError(f"Некоректне число: {text}")
        compact = compact.replace(",", ".")
    elif "," in compact and "." in compact:
        raise ParseError(f"Некоректне число: {text}")

    try:
        val = float(compact)
    except ValueError as exc:
        raise ParseError(f"Некоректне число: {text}") from exc

    if not math.isfinite(val):
        raise ParseError(f"Некоректне число: {text}")

    return val


def parse_numbers(items: list) -> tuple[list[float], list[str]]:
    """Реалізуйте за умовою завдання."""
    if not isinstance(items, list):
        raise ValueError("Очікується список")

    values: list[float] = []
    errors: list[str] = []

    for idx, item in enumerate(items, start=1):
        try:
            values.append(parse_one(item))
        except ParseError as exc:
            errors.append(f"Елемент {idx}: {exc}")

    return values, errors