"""МКР PP. Завдання 03: Який CSS-селектор переможе."""
import re


_SIMPLE_PART_RE = re.compile(
    r"""
    ^(?:
        \*                                          # універсальний селектор *
        |[a-zA-Z][a-zA-Z0-9-]*                      # тег (наприклад, p, div, h1)
    )?
    (?:
        \#[a-zA-Z_-][a-zA-Z0-9_-]*                  # #id
        |\.[a-zA-Z_-][a-zA-Z0-9_-]*                 # .class
        |\[[^\]]+\]                                 # [attr=val]
        |::[a-zA-Z-]+                               # ::pseudo-element
        |:[a-zA-Z-]+(?:\([^()]*\))?                 # :pseudo-class
    )*$
    """,
    re.VERBOSE,
)

_TOKEN_RE = re.compile(
    r"""
    (\#[a-zA-Z_-][a-zA-Z0-9_-]*)                    # група 1: ID
    |(\.[a-zA-Z_-][a-zA-Z0-9_-]*|\[[^\]]+\]|:(?!:)[a-zA-Z-]+(?:\([^()]*\))?)  # група 2: клас, атрибут, псевдоклас
    |(::[a-zA-Z-]+|[a-zA-Z][a-zA-Z0-9-]*)           # група 3: псевдоелемент або тег
    """,
    re.VERBOSE,
)


def _specificity(selector: str) -> tuple[int, int, int]:
    """Повертає кортеж специфічності (id_count, class_count, type_count) або кидає ValueError."""
    if not isinstance(selector, str):
        raise ValueError(f"Непідтримуваний селектор: {selector}")

    cleaned = selector.strip()
    if not cleaned or "," in cleaned:
        raise ValueError(f"Непідтримуваний селектор: {selector}")

    # Нормалізуємо комбінатори >, +, ~ та пробіли
    normalized = re.sub(r"\s*([>+~])\s*", r" \1 ", cleaned)
    parts = normalized.split()

    # Комбінатор не може бути на початку, в кінці або йти двічі поспіль
    combinators = {">", "+", "~"}
    if parts[0] in combinators or parts[-1] in combinators:
        raise ValueError(f"Непідтримуваний селектор: {selector}")

    a = b = c = 0
    prev_comb = False

    for part in parts:
        if part in combinators:
            if prev_comb:
                raise ValueError(f"Непідтримуваний селектор: {selector}")
            prev_comb = True
            continue

        prev_comb = False
        if not _SIMPLE_PART_RE.match(part):
            raise ValueError(f"Непідтримуваний селектор: {selector}")

        for match in _TOKEN_RE.finditer(part):
            if match.group(1):
                a += 1
            elif match.group(2):
                b += 1
            elif match.group(3):
                c += 1

    return (a, b, c)


def css_winner(selectors: list[str]) -> str:
    """Реалізуйте за умовою завдання."""
    if not isinstance(selectors, list) or not selectors:
        raise ValueError("Список селекторів не може бути порожнім")

    best_spec: tuple[int, int, int] | None = None
    best_sel = ""
    best_idx = 0

    for idx, sel in enumerate(selectors, start=1):
        spec = _specificity(sel)
        # При однаковій специфічності перемагає пізніший селектор (>=)
        if best_spec is None or spec >= best_spec:
            best_spec = spec
            best_sel = sel.strip()
            best_idx = idx

    a, b, c = best_spec
    return f"Переможець: {best_sel} ({a},{b},{c}); номер: {best_idx}"