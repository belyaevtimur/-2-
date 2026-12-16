"""Граф зависимостей: BFS без рекурсии, циклы, обратные зависимости."""
from collections import deque

from cargo import RepoError, fetch, fetch_test, latest_version


def direct_deps(cfg):
    """Прямые зависимости корневого пакета (этап 2)."""
    if cfg["test_mode"]:
        return fetch_test(cfg["repo"], cfg["package_name"])
    return fetch(cfg["package_name"], cfg["package_version"])


def deps_of(cfg, name, is_root):
    """Прямые зависимости пакета; для не-корневых берём последнюю
    стабильную версию."""
    if cfg["test_mode"]:
        return fetch_test(cfg["repo"], name)
    try:
        version = cfg["package_version"] if is_root \
            else latest_version(name)
        return fetch(name, version)
    except RepoError:
        return []


def bfs(cfg):
    """BFS без рекурсии: (узлы, рёбра, обратные рёбра-циклы)."""
    root = cfg["package_name"]
    queue = deque([(root, 0)])
    seen = {root}
    edges, cycles = [], []
    while queue:
        name, depth = queue.popleft()
        if depth >= cfg["max_depth"]:
            continue
        for dep in deps_of(cfg, name, depth == 0):
            edges.append((name, dep))
            if dep in seen:
                cycles.append((name, dep))
                continue
            seen.add(dep)
            queue.append((dep, depth + 1))
    return sorted(seen), edges, cycles


def reverse_deps(cfg):
    """Обратные зависимости: тот же обход по перевёрнутым рёбрам."""
    _, edges, _ = bfs(cfg)
    incoming = {}
    for src, dst in edges:
        incoming.setdefault(dst, []).append(src)
    root = cfg["package_name"]
    queue = deque([root])
    seen = {root}
    while queue:
        node = queue.popleft()
        for parent in incoming.get(node, []):
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    return sorted(seen - {root})
