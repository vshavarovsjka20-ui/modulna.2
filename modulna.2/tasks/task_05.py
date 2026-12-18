"""МКР PP. Завдання 05: Ланцюжок перенаправлень."""
from urllib.parse import urljoin, urlparse
import requests


REDIRECT_CODES = {301, 302, 303, 307, 308}


def _normalize_path(url_or_path: str) -> str:
    """Повертає шлях із query-рядком (наприклад, '/new' або '/new?x=1')."""
    parsed = urlparse(url_or_path)
    path = parsed.path or "/"
    if not path.startswith("/"):
        path = "/" + path
    if parsed.query:
        return f"{path}?{parsed.query}"
    return path


def trace_redirects(base_url: str, path: str, max_hops: int = 5) -> str:
    """Реалізуйте за умовою завдання."""
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError("Некоректний base_url")
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Некоректний шлях")
    if not isinstance(max_hops, int) or max_hops < 0:
        raise ValueError("Некоректний max_hops")

    base = base_url.rstrip("/")
    current_path = _normalize_path(path.strip())
    current_url = urljoin(base + "/", current_path.lstrip("/"))

    visited: set[str] = set()
    lines: list[str] = []
    redirects = 0

    while True:
        if current_path in visited:
            raise ValueError(f"Цикл перенаправлень: {current_path}")
        visited.add(current_path)

        try:
            response = requests.get(current_url, allow_redirects=False, timeout=5)
        except requests.exceptions.RequestException as exc:
            raise ValueError(f"Помилка з'єднання: {current_url}") from exc

        code = response.status_code
        step = redirects + 1

        if code in REDIRECT_CODES:
            location = response.headers.get("Location")
            if not location or not location.strip():
                raise ValueError(f"Відсутній заголовок Location для статусу {code}")

            next_url = urljoin(current_url, location.strip())
            next_path = _normalize_path(next_url)

            lines.append(f"Крок {step}: {current_path} -> {code} -> {next_path}")
            redirects += 1

            if redirects > max_hops:
                raise ValueError(f"Забагато перенаправлень (понад {max_hops})")

            current_url = next_url
            current_path = next_path
        else:
            lines.append(f"Крок {step}: {current_path} -> {code}")
            lines.append(f"Результат: {code}; перенаправлень: {redirects}")
            return "\n".join(lines)