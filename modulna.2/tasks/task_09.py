"""МКР. Завдання 09: Агрегатор журналу з файлу."""


ALLOWED_LEVELS = {"INFO", "WARN", "ERROR"}


def summarize_log(path: str) -> tuple[dict[str, dict], list[str]]:
    """Реалізуйте за умовою завдання."""
    stats: dict[str, dict[str, int]] = {}
    errors: list[str] = []

    with open(path, encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue

            parts = line.split(";")
            if len(parts) != 3:
                errors.append(f"Рядок {line_no}: очікується 3 поля")
                continue

            level = parts[0].strip()
            service = parts[1].strip()
            ms_raw = parts[2].strip()

            if level not in ALLOWED_LEVELS:
                errors.append(f"Рядок {line_no}: некоректний рівень")
                continue

            if not service:
                errors.append(f"Рядок {line_no}: порожній сервіс")
                continue

            if not ms_raw.isdigit():
                errors.append(f"Рядок {line_no}: некоректний час")
                continue

            ms = int(ms_raw)

            if service not in stats:
                stats[service] = {"count": 0, "total_ms": 0, "max_ms": ms}

            stats[service]["count"] += 1
            stats[service]["total_ms"] += ms
            if ms > stats[service]["max_ms"]:
                stats[service]["max_ms"] = ms

    summary: dict[str, dict] = {}
    for service, data in stats.items():
        count = data["count"]
        avg_ms = round(data["total_ms"] / count, 2)
        summary[service] = {
            "count": count,
            "avg_ms": avg_ms,
            "max_ms": data["max_ms"],
        }

    return summary, errors