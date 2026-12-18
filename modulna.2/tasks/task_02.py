"""МКР PP. Завдання 02: Аудит HTML-сторінки."""
from bs4 import BeautifulSoup


def page_audit(html: str) -> list[str]:
    """Реалізуйте за умовою завдання."""
    if not isinstance(html, str):
        raise ValueError("Очікується рядок")

    soup = BeautifulSoup(html, "html.parser")
    issues: list[str] = []

    # 1. Перевірка <title>
    title_tag = soup.find("title")
    if title_tag is None or not title_tag.get_text(strip=True):
        issues.append("Немає заголовка title")

    # 2. Перевірка атрибута lang у <html>
    html_tag = soup.find("html")
    lang_val = html_tag.get("lang") if html_tag else None
    if not isinstance(lang_val, str) or not lang_val.strip():
        issues.append("Немає атрибута lang у html")

    # 3. Перевірка <img> без атрибута alt
    for img in soup.find_all("img"):
        if not img.has_attr("alt"):
            src_val = img.get("src")
            src_label = src_val.strip() if isinstance(src_val, str) and src_val.strip() else "(без src)"
            issues.append(f"Зображення без alt: {src_label}")

    # 4. Перевірка ієрархії заголовків h1..h6
    headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
    if headings:
        levels = [int(h.name[1]) for h in headings]

        if levels[0] != 1:
            issues.append(f"Перший заголовок h{levels[0]}, а не h1")

        for prev, curr in zip(levels, levels[1:]):
            if curr > prev + 1:
                issues.append(f"Пропуск рівня заголовка: h{prev} -> h{curr}")

        h1_count = levels.count(1)
        if h1_count > 1:
            issues.append(f"Кілька h1: {h1_count}")

    # 5. Перевірка блокувальних скриптів у <head>
    head_tag = soup.find("head")
    if head_tag is not None:
        for script in head_tag.find_all("script"):
            src_val = script.get("src")
            if not isinstance(src_val, str) or not src_val.strip():
                continue
            script_type = script.get("type")
            is_module = isinstance(script_type, str) and script_type.strip().lower() == "module"
            if not script.has_attr("defer") and not script.has_attr("async") and not is_module:
                issues.append(f"Блокувальний скрипт у head: {src_val.strip()}")

    return issues