"""Получение зависимостей Cargo без сторонних библиотек (этап 2)."""
import json
import urllib.request

BASE = "https://crates.io/api/v1/crates"
HEADERS = {"User-Agent": "dep-graph-tool (учебный проект)"}


class RepoError(Exception):
    """Ошибка получения данных о зависимостях."""


def get_json(url):
    """Выполняет GET-запрос и разбирает ответ как JSON."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.load(resp)
    except Exception as exc:
        raise RepoError(f"crates.io недоступен ({url}): {exc}") from exc


def latest_version(name):
    """Последняя стабильная версия пакета на crates.io."""
    data = get_json(f"{BASE}/{name}")
    version = data.get("max_stable_version") or data.get("max_version")
    if not version:
        raise RepoError(f"у пакета {name} нет версий")
    return version


def fetch(name, version):
    """Прямые обычные зависимости пакета заданной версии."""
    data = get_json(f"{BASE}/{name}/{version}/dependencies")
    return [item["crate_id"]
            for item in data.get("dependencies", [])
            if item.get("kind") == "normal"]


def fetch_test(path, name):
    """Прямые зависимости из тестового репозитория (JSON-файл)."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        raise RepoError(f"файл тестового репозитория: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise RepoError(f"неверный JSON в репозитории: {exc}") from exc
    if name not in data:
        raise RepoError(f"пакет {name} не найден в тестовом репозитории")
    return list(data[name])
