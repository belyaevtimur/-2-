"""Точка входа: визуализатор графа зависимостей Cargo (вариант 4)."""
import argparse
import sys

from config import ConfigError, load, show
from graph import bfs, direct_deps, reverse_deps
from visual import ascii_tree, d2, save_svg
from cargo import RepoError


def stage_config(cfg):
    """Этап 1: вывести все параметры в формате ключ-значение."""
    show(cfg)


def stage_direct(cfg):
    """Этап 2: вывести все прямые зависимости пакета."""
    for dep in direct_deps(cfg):
        print(dep)


def stage_graph(cfg):
    """Этап 3: вывести рёбра графа и найденные циклы."""
    _, edges, cycles = bfs(cfg)
    for src, dst in edges:
        print(f"{src} -> {dst}")
    for src, dst in cycles:
        print(f"цикл: {src} -> {dst}", file=sys.stderr)


def stage_reverse(cfg):
    """Этап 4: вывести обратные зависимости пакета."""
    for name in reverse_deps(cfg):
        print(name)


def stage_visual(cfg):
    """Этап 5: D2-текст, SVG-файл и, при параметре, ASCII-дерево."""
    _, edges, _ = bfs(cfg)
    print(d2(edges))
    save_svg(edges, cfg["image_file"])
    print(f"SVG сохранён: {cfg['image_file']}")
    if cfg["ascii_tree"]:
        print(ascii_tree(edges, cfg["package_name"]))


STAGES = {
    "config": stage_config,
    "direct": stage_direct,
    "graph": stage_graph,
    "reverse": stage_reverse,
    "visual": stage_visual,
}


def parse_args(argv):
    """Опции командной строки: путь к конфигу и режим работы."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--stage", default="visual",
                        choices=sorted(STAGES))
    return parser.parse_args(argv)


def main(argv):
    """Загрузка конфига, выбор этапа, обработка ошибок."""
    args = parse_args(argv)
    try:
        cfg = load(args.config)
        STAGES[args.stage](cfg)
    except (ConfigError, RepoError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
