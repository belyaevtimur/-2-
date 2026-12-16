"""Визуализация: язык D2, SVG без внешних утилит, ASCII-дерево."""
import math

SIZE = 640
NODE = 56
RADIUS = 210
FILL = "#eef3ff"


def d2(edges):
    """Текстовое представление графа на языке D2."""
    lines = [f"{a} -> {b}" for a, b in edges]
    return "\n".join(lines) + "\n"


def positions(names):
    """Раскладывает узлы по окружности вокруг центра холста."""
    out = {}
    total = max(len(names), 1)
    for i, name in enumerate(names):
        angle = 2 * math.pi * i / total - math.pi / 2
        out[name] = (SIZE / 2 + RADIUS * math.cos(angle),
                     SIZE / 2 + RADIUS * math.sin(angle))
    return out


def svg_edges(edges, pos):
    """Строки SVG для рёбер: линии, обрезанные у границы узла."""
    lines = []
    half = NODE / 2 + 4
    for src, dst in edges:
        x1, y1 = pos[src]
        x2, y2 = pos[dst]
        dx, dy = x2 - x1, y2 - y1
        norm = math.hypot(dx, dy) or 1
        x2, y2 = x2 - dx / norm * half, y2 - dy / norm * half
        lines.append(f'<line x1="{x1:g}" y1="{y1:g}" '
                     f'x2="{x2:g}" y2="{y2:g}" '
                     'stroke="#345" stroke-width="2"/>')
    return lines


def svg_nodes(names, pos):
    """Строки SVG для узлов: скруглённый прямоугольник с подписью."""
    lines = []
    for name in names:
        x, y = pos[name]
        lines.append(f'<rect x="{x - NODE / 2:g}" '
                     f'y="{y - NODE / 2:g}" width="{NODE}" '
                     f'height="{NODE}" rx="10" fill="{FILL}" '
                     'stroke="#345"/>')
        lines.append(f'<text x="{x:g}" y="{y + 4:g}" '
                     'text-anchor="middle" '
                     'font-family="sans-serif" '
                     f'font-size="14">{name}</text>')
    return lines


def save_svg(edges, path):
    """Сохраняет изображение графа в SVG-файл."""
    names = sorted({node for edge in edges for node in edge})
    pos = positions(names)
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{SIZE}" height="{SIZE}">',
            f'<rect width="{SIZE}" height="{SIZE}" fill="white"/>']
    body = svg_edges(edges, pos) + svg_nodes(names, pos)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(head + body) + "\n</svg>\n")


def ascii_tree(edges, root):
    """ASCII-дерево зависимостей; обход итеративный, повторы помечены."""
    children = {}
    for src, dst in edges:
        children.setdefault(src, []).append(dst)
    lines = [root]
    stack, used = [(root, "")], {root}
    while stack:
        node, prefix = stack.pop()
        kids = children.get(node, [])
        for i, kid in enumerate(kids):
            branch = "`-- " if i == len(kids) - 1 else "|-- "
            mark = " (повтор)" if kid in used else ""
            lines.append(f"{prefix}{branch}{kid}{mark}")
            if kid not in used:
                used.add(kid)
                shift = "    " if i == len(kids) - 1 else "|   "
                stack.append((kid, prefix + shift))
    return "\n".join(lines)
