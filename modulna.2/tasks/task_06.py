"""МКР PP. Завдання 06: Ввічливий збір каталогу."""
import re
import time
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup


USER_AGENT = "ClassBot/1.0"


def _parse_robots(robots_text: str, agent: str) -> tuple[list[tuple[str, str]], float | None]:
    agent_lower = agent.lower()
    agent_short = agent_lower.split("/", 1)[0]

    groups: list[tuple[list[str], list[tuple[str, str]], float | None]] = []
    cur_agents: list[str] = []
    cur_rules: list[tuple[str, str]] = []
    cur_delay: float | None = None
    in_rules = False

    for raw_line in robots_text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            if in_rules and cur_agents:
                groups.append((cur_agents, cur_rules, cur_delay))
                cur_agents, cur_rules, cur_delay, in_rules = [], [], None, False
            continue

        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip().lower()
        val = val.strip()

        if key == "user-agent":
            if in_rules and cur_agents:
                groups.append((cur_agents, cur_rules, cur_delay))
                cur_agents, cur_rules, cur_delay, in_rules = [], [], None, False
            cur_agents.append(val.lower())
        elif key in ("disallow", "allow"):
            in_rules = True
            if val:
                cur_rules.append((key, val))
        elif key == "crawl-delay":
            in_rules = True
            try:
                cur_delay = float(val)
            except ValueError:
                pass

    if cur_agents:
        groups.append((cur_agents, cur_rules, cur_delay))

    specific_rules: list[tuple[str, str]] = []
    specific_delay: float | None = None
    has_specific = False

    wildcard_rules: list[tuple[str, str]] = []
    wildcard_delay: float | None = None

    for agents, rules, delay in groups:
        if any(a in (agent_lower, agent_short) or agent_lower.startswith(a) for a in agents if a != "*"):
            has_specific = True
            specific_rules.extend(rules)
            if delay is not None:
                specific_delay = delay
        elif "*" in agents:
            wildcard_rules.extend(rules)
            if delay is not None:
                wildcard_delay = delay

    if has_specific:
        return specific_rules, specific_delay
    return wildcard_rules, wildcard_delay


def _is_allowed(rules: list[tuple[str, str]], path_with_query: str) -> bool:
    best_len = -1
    allowed = True
    for directive, pattern in rules:
        if path_with_query.startswith(pattern) and len(pattern) >= best_len:
            if len(pattern) == best_len and directive == "allow":
                allowed = True
            elif len(pattern) > best_len:
                best_len = len(pattern)
                allowed = (directive == "allow")
    return allowed


def _parse_price(raw_price: str) -> float | None:
    cleaned = re.sub(r"[\s\u00a0\u202f]+", "", raw_price).replace(",", ".")
    match = re.search(r"\d+(?:\.\d+)?", cleaned)
    return float(match.group(0)) if match else None


def _path_and_query(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path or "/"
    return f"{path}?{parsed.query}" if parsed.query else path


def scrape_catalog(base_url: str, max_pages: int = 20) -> list[dict]:
    """Реалізуйте за умовою завдання."""
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("Некоректний base_url")
    if not isinstance(max_pages, int) or max_pages <= 0:
        raise ValueError("Некоректний max_pages")

    base = base_url.rstrip("/") + "/"
    headers = {"User-Agent": USER_AGENT}

    robots_url = urljoin(base, "robots.txt")
    rules: list[tuple[str, str]] = []
    delay: float | None = None

    try:
        robots_resp = requests.get(robots_url, headers=headers, timeout=5)
        if robots_resp.status_code == 200:
            rules, delay = _parse_robots(robots_resp.text, USER_AGENT)
    except requests.exceptions.RequestException as exc:
        raise ValueError(f"Помилка з'єднання: {robots_url}") from exc

    current_url: str | None = urljoin(base, "catalog")
    visited: set[str] = set()
    items: list[dict] = []
    pages_fetched = 0

    while current_url and pages_fetched < max_pages:
        if current_url in visited:
            break

        rel_path = _path_and_query(current_url)
        if not _is_allowed(rules, rel_path):
            break

        if pages_fetched > 0 and delay and delay > 0:
            time.sleep(delay)

        visited.add(current_url)
        try:
            resp = requests.get(current_url, headers=headers, timeout=5)
        except requests.exceptions.RequestException as exc:
            raise ValueError(f"Помилка з'єднання: {current_url}") from exc

        if resp.status_code != 200:
            raise ValueError(f"HTTP {resp.status_code}: {current_url}")

        pages_fetched += 1
        html = resp.content.decode("utf-8", errors="replace")
        soup = BeautifulSoup(html, "html.parser")

        for card in soup.select(".product"):
            name_el = card.select_one(".name")
            price_el = card.select_one(".price")
            stock_el = card.select_one(".stock")

            if not name_el:
                continue

            name = " ".join(name_el.get_text().split())
            href = name_el.get("href", "")
            item_url = urljoin(current_url, href.strip()) if isinstance(href, str) and href.strip() else ""

            price_text = price_el.get_text() if price_el else ""
            price = _parse_price(price_text)

            stock_text = " ".join(stock_el.get_text().split()).lower() if stock_el else ""
            in_stock = ("в наявності" in stock_text) and ("немає" not in stock_text)

            items.append({
                "name": name,
                "price": price,
                "in_stock": in_stock,
                "url": item_url,
            })

        next_link = soup.select_one('a[rel~="next"]')
        next_href = next_link.get("href") if next_link else None
        current_url = urljoin(current_url, next_href.strip()) if isinstance(next_href, str) and next_href.strip() else None

    return items