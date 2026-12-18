"""МКР PP. Завдання 01: Розбір HTTP-відповіді."""


def summarize_response(raw: str) -> str:
    """Реалізуйте за умовою завдання."""
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("Некоректний рядок стану")

    # Відокремлюємо заголовки від тіла відповіді (підтримка \r\n\r\n та \n\n)
    if "\r\n\r\n" in raw:
        head, body = raw.split("\r\n\r\n", 1)
    elif "\n\n" in raw:
        head, body = raw.split("\n\n", 1)
    else:
        head, body = raw, ""

    lines = head.splitlines()
    if not lines:
        raise ValueError("Некоректний рядок стану")

    # 1. Розбір рядка стану: HTTP/<версія> <код> <опис>
    status_line = lines[0].strip()
    parts = status_line.split(" ", 2)
    if len(parts) < 3 or not parts[0].startswith("HTTP/"):
        raise ValueError("Некоректний рядок стану")

    version = parts[0][5:]
    if not version or not parts[1].isdigit() or len(parts[1]) != 3:
        raise ValueError("Некоректний рядок стану")

    code = int(parts[1])
    reason = parts[2].strip()
    if not reason:
        raise ValueError("Некоректний рядок стану")

    # Категорія статусу
    if 100 <= code < 200:
        category = "інформаційний"
    elif 200 <= code < 300:
        category = "успіх"
    elif 300 <= code < 400:
        category = "перенаправлення"
    elif 400 <= code < 500:
        category = "помилка клієнта"
    elif 500 <= code < 600:
        category = "помилка сервера"
    else:
        raise ValueError("Некоректний рядок стану")

    # 2. Розбір заголовків (регістронезалежно)
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError("Некоректний заголовок")
        key, val = line.split(":", 1)
        headers[key.strip().lower()] = val.strip()

    # Content-Type (відкидаємо параметри після ';', наприклад charset)
    content_type_raw = headers.get("content-type", "")
    mime_type = content_type_raw.split(";", 1)[0].strip() if content_type_raw else "не вказано"

    # 3. Довжина тіла у байтах (UTF-8) та порівняння з Content-Length
    actual_bytes = len(body.encode("utf-8"))

    content_length_raw = headers.get("content-length")
    if content_length_raw is None:
        cl_status = "не вказано"
    else:
        if not content_length_raw.isdigit():
            raise ValueError("Некоректний Content-Length")
        expected_bytes = int(content_length_raw)
        cl_status = "збігається" if expected_bytes == actual_bytes else "не збігається"

    return (
        f"Статус: {code} {reason} ({category})\n"
        f"Тип: {mime_type}\n"
        f"Довжина тіла: {actual_bytes} байт\n"
        f"Content-Length: {cl_status}"
    )