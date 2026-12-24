#!/usr/bin/env python3

from pathlib import Path
import re
import sys


SVG_NAMES = (
    "github-contribution-grid-snake.svg",
    "github-contribution-grid-snake-dark.svg",
)
BAIT_SPACING = 7
ANIMATION_DURATION_MS = 300_000
EAT_FADE_STEPS = 6
CELL_PATTERN = re.compile(
    r'<rect class="(?P<classes>c(?: [^"]+)?)" '
    r'x="(?P<x>[0-9.]+)" y="(?P<y>[0-9.]+)"(?P<rest>[^>]*/>)'
)


def grid_cells(svg: str) -> list[tuple[str, int, int]]:
    return [
        (
            match.group("classes"),
            int(float(match.group("x"))),
            int(float(match.group("y"))),
        )
        for match in CELL_PATTERN.finditer(svg)
    ]


def snake_route(cells: list[tuple[str, int, int]]) -> list[tuple[int, int]]:
    columns = sorted({x for _, x, _ in cells})
    rows = sorted({y for _, _, y in cells})

    route = []
    for row_index, y in enumerate(rows):
        row_columns = columns if row_index % 2 == 0 else reversed(columns)
        route.extend((x - 2, y - 2) for x in row_columns)

    x, y = route[-1]
    first_x, first_y = route[0]
    return_path = []

    def append_line(end_x: int, end_y: int) -> None:
        nonlocal x, y
        while x != end_x or y != end_y:
            if x != end_x:
                x += 16 if end_x > x else -16
            else:
                y += 16 if end_y > y else -16
            return_path.append((x, y))

    append_line(x, y + 16)
    append_line(first_x - 16, y)
    append_line(first_x - 16, first_y)
    append_line(first_x, first_y)
    return route + return_path


def animation_bait_cells(
    cells: list[tuple[str, int, int]], route: list[tuple[int, int]]
) -> list[tuple[int, int, int]]:
    route_indexes = {}
    for index, (x, y) in enumerate(route):
        route_indexes.setdefault((x + 2, y + 2), index)

    if any((x, y) not in route_indexes for _, x, y in cells):
        raise ValueError("Contribution graph route does not cover every cell")

    bait_cells = [
        (x, y, route_indexes[(x, y)])
        for classes, x, y in cells
        if classes == "c" and route_indexes[(x, y)] % BAIT_SPACING == 0
    ]
    if not bait_cells:
        raise ValueError("Contribution graph has no zero-contribution bait cells")
    return bait_cells


def animation_css(
    cells: list[tuple[str, int, int]], route: list[tuple[int, int]]
) -> str:
    path_steps = len(route) - 1
    bait_cells = animation_bait_cells(cells, route)

    rules = [
        ".c{animation:none!important}",
        ".s{clip-path:url(#snake-empty-cells)!important}",
        ".u{display:none!important}",
    ]

    for index, (_, _, path_index) in enumerate(bait_cells):
        start = path_index / path_steps * 100
        end = min(path_index + EAT_FADE_STEPS, path_steps) / path_steps * 100
        rules.append(
            f"@keyframes eat-empty-{index}{{"
            f"0%,{start:.5f}%{{fill:var(--c1);transform:scale(1);opacity:1}}"
            f"{end:.5f}%,100%{{fill:var(--ce);transform:scale(.1);opacity:0}}}}"
        )
        rules.append(
            f".empty-{index}{{fill:var(--c1);transform-box:fill-box;"
            "transform-origin:center;"
            f"animation:eat-empty-{index} {ANIMATION_DURATION_MS}ms linear infinite!important}}"
        )

    for segment in range(4):
        keyframes = []
        for step in range(path_steps + 1):
            position_index = step - segment
            if position_index < 0:
                x = route[0][0] + position_index * 16
                y = route[0][1]
            else:
                x, y = route[position_index]
            percentage = step / path_steps * 100
            keyframes.append(
                f"{percentage:.5f}%{{transform:translate({x}px,{y}px)}}"
            )
        rules.append(f"@keyframes move-snake-{segment}{{{''.join(keyframes)}}}")
        rules.append(
            f".s.s{segment}{{animation:move-snake-{segment} "
            f"{ANIMATION_DURATION_MS}ms linear infinite!important}}"
        )

    return "\n" + "\n".join(rules) + "\n"


def preserve_contributions(source: Path, destination: Path) -> None:
    svg = source.read_text()
    if svg.count("</style>") != 1 or svg.count("</svg>") != 1:
        raise ValueError(f"{source} must contain one SVG style block and root")

    cells = grid_cells(svg)
    if not cells:
        raise ValueError(f"{source} contains no contribution cells")
    route = snake_route(cells)
    css = animation_css(cells, route)
    selected_bait = animation_bait_cells(cells, route)
    bait_indexes = iter(range(len(selected_bait)))
    bait_positions = {(x, y) for x, y, _ in selected_bait}

    def add_empty_class(match: re.Match[str]) -> str:
        position = (int(float(match.group("x"))), int(float(match.group("y"))))
        if match.group("classes") != "c" or position not in bait_positions:
            return match.group(0)
        animated_bait = match.group(0).replace(
            'class="c"', f'class="c empty-{next(bait_indexes)}"', 1
        )
        return match.group(0) + animated_bait

    svg = CELL_PATTERN.sub(add_empty_class, svg)
    svg = svg.replace("</style>", f"{css}</style>", 1)

    clip_path = "".join(
        f"M{x} {y}h12v12h-12z"
        for classes, x, y in cells
        if classes == "c"
    )
    svg = svg.replace(
        "</svg>",
        (
            '<defs><clipPath id="snake-empty-cells" '
            'clipPathUnits="userSpaceOnUse">'
            f'<path d="{clip_path}"/></clipPath></defs></svg>'
        ),
        1,
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(svg)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Pass the generated SVG directory and output directory")

    source_dir, output_dir = map(Path, sys.argv[1:])
    for name in SVG_NAMES:
        preserve_contributions(source_dir / name, output_dir / name)


if __name__ == "__main__":
    main()
