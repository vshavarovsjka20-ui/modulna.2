"""МКР PP. Завдання 07: Виторг за містами."""
from decimal import Decimal, ROUND_HALF_UP


def _format_uah(kop: int) -> str:
    """Форматує суму з цілих копійок у рядок виду '389,91 грн'."""
    whole = kop // 100
    cents = kop % 100
    return f"{whole},{cents:02d} грн"


def _item_total_kop(item: dict) -> int:
    """Обчислює вартість однієї позиції у цілих копійках з урахуванням знижки (%)."""
    qty = Decimal(str(item.get("qty", 0)))
    price_kop = Decimal(str(item.get("price_kop", 0)))
    discount = Decimal(str(item.get("discount", 0) or 0))

    raw_total = qty * price_kop * (Decimal(100) - discount) / Decimal(100)
    return int(raw_total.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def revenue_by_city(payload: dict) -> list[str]:
    """Реалізуйте за умовою завдання."""
    if not isinstance(payload, dict):
        raise ValueError("Помилка API: None")

    status = payload.get("status")
    if status != "ok":
        raise ValueError(f"Помилка API: {status}")

    orders = payload.get("data") or []
    city_stats: dict[str, list[int]] = {}  # city -> [count, total_kop]
    total_orders = 0
    total_kop = 0

    for order in orders:
        if not isinstance(order, dict) or order.get("status") != "paid":
            continue

        customer = order.get("customer")
        raw_city = customer.get("city") if isinstance(customer, dict) else None
        city = raw_city.strip() if isinstance(raw_city, str) and raw_city.strip() else "Невідомо"

        order_kop = sum(_item_total_kop(it) for it in (order.get("items") or []) if isinstance(it, dict))

        if city not in city_stats:
            city_stats[city] = [0, 0]
        city_stats[city][0] += 1
        city_stats[city][1] += order_kop

        total_orders += 1
        total_kop += order_kop

    if total_orders == 0:
        return ["Немає оплачених замовлень"]

    sorted_cities = sorted(city_stats.items(), key=lambda kv: (-kv[1][1], kv[0]))

    result = [
        f"{city}: {count} замовл., {_format_uah(kop)}"
        for city, (count, kop) in sorted_cities
    ]
    result.append(f"Усього: {total_orders} замовл., {_format_uah(total_kop)}")
    return result