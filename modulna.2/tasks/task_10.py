"""МКР. Завдання 10: Конвертер JSON і CSV."""
import csv
import io
import json


def records_to_json(records: list) -> str:
    """Реалізуйте за умовою завдання."""
    if not isinstance(records, list):
        raise ValueError("Очікується список записів")

    items: list[dict] = []
    for rec in records:
        if not isinstance(rec, dict):
            raise ValueError("Кожен запис має бути словником")

        name = rec.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некоректна назва товару")

        qty = rec.get("qty")
        price = rec.get("price")
        if isinstance(qty, bool) or not isinstance(qty, (int, float)) or qty < 0:
            raise ValueError("Некоректна кількість")
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Некоректна ціна")

        total = round(float(qty) * float(price), 2)
        items.append({
            "name": name.strip(),
            "qty": qty,
            "price": price,
            "total": total,
        })

    return json.dumps({"items": items}, ensure_ascii=False, indent=2)


def json_to_csv(text: str) -> str:
    """Реалізуйте за умовою завдання."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Некоректний JSON")

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("Некоректний JSON") from exc

    if isinstance(data, dict) and isinstance(data.get("items"), list):
        raw_items = data["items"]
    elif isinstance(data, list):
        raw_items = data
    else:
        raise ValueError("Очікується об'єкт зі списком items")

    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["name", "qty", "price", "total"])

    for item in raw_items:
        if not isinstance(item, dict):
            raise ValueError("Кожен елемент items має бути словником")
        if "name" not in item or "qty" not in item or "price" not in item:
            raise ValueError("Відсутні обов'язкові поля запису")

        name = str(item["name"])
        qty = item["qty"]
        price = item["price"]
        total = item["total"] if "total" in item else round(float(qty) * float(price), 2)
        writer.writerow([name, qty, price, total])

    return buf.getvalue().rstrip("\n")