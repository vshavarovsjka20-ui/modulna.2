"""МКР. Завдання 04: Звірка скрипта з DOM."""
import re
from bs4 import BeautifulSoup


_DOM_ID_CALL_RE = re.compile(
    r"""
    document\s*\.\s*
    (?:
        getElementById\s*\(\s*(['"])([^'"]+)\1\s*\)
        |
        querySelector(?:All)?\s*\(\s*(['"])\#([^\s'".#\[\]:>+~(),]+)\3\s*\)
    )
    """,
    re.VERBOSE,
)


def check_script(html: str, js: str) -> list[str]:
    """Реалізуйте за умовою завдання."""
    if not isinstance(html, str) or not isinstance(js, str):
        raise ValueError("Очікується рядок")

    soup = BeautifulSoup(html, "html.parser")
    issues: list[str] = []

    # 1. Збираємо всі id у DOM та фіксуємо дублікати (по одному повідомленню на кожен дубльований id)
    existing_ids: set[str] = set()
    reported_dups: set[str] = set()

    for tag in soup.find_all(True):
        raw_id = tag.get("id")
        if isinstance(raw_id, str):
            el_id = raw_id.strip()
            if el_id:
                if el_id in existing_ids:
                    if el_id not in reported_dups:
                        issues.append(f"Дубль id: {el_id}")
                        reported_dups.add(el_id)
                else:
                    existing_ids.add(el_id)

    # 2. Перевіряємо звернення в JS до елементів за id (getElementById та querySelector('#id'))
    checked_js_ids: set[str] = set()
    for match in _DOM_ID_CALL_RE.finditer(js):
        target_id = match.group(2) if match.group(2) is not None else match.group(4)
        if target_id and target_id not in checked_js_ids:
            checked_js_ids.add(target_id)
            if target_id not in existing_ids:
                issues.append(f"Немає елемента #{target_id}")

    # 3. Перевіряємо вбудовані обробники подій (атрибути, що починаються з 'on')
    for tag in soup.find_all(True):
        for attr in tag.attrs:
            attr_lower = attr.lower()
            if attr_lower.startswith("on") and len(attr_lower) > 2:
                issues.append(f"Вбудований обробник {attr_lower} у <{tag.name}>")

    return issues