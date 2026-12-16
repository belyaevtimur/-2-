"""Загрузка и проверка JSON-конфигурации (этап 1, вариант 4)."""
import json

REQUIRED = [
    "package_name",
    "repo",
    "test_mode",
    "package_version",
    "image_file",
    "ascii_tree",
    "max_depth",
]


class ConfigError(Exception):
    """Ошибка конфигурации."""


def load(path):
    """Читает конфиг и проверяет все параметры."""
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except OSError as exc:
        raise ConfigError(f"файл конфига не читается: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"неверный JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError("корень JSON должен быть объектом")
    missing = [k for k in REQUIRED if k not in raw]
    if missing:
        raise ConfigError("нет ключей: " + ", ".join(missing))
    check_types(raw)
    return raw


def check_types(cfg):
    """Проверяет тип и допустимое значение каждого параметра."""
    for key in ("package_name", "repo", "package_version",
                "image_file"):
        if not isinstance(cfg[key], str) or not cfg[key]:
            raise ConfigError(f"{key}: ожидается непустая строка")
    for key in ("test_mode", "ascii_tree"):
        if not isinstance(cfg[key], bool):
            raise ConfigError(f"{key}: ожидается булево значение")
    depth = cfg["max_depth"]
    if not isinstance(depth, int) or isinstance(depth, bool) \
            or depth < 1:
        raise ConfigError("max_depth: целое число не меньше 1")


def show(cfg):
    """Печатает все параметры в формате ключ-значение (только этап 1)."""
    for key in REQUIRED:
        print(f"{key} = {cfg[key]}")
