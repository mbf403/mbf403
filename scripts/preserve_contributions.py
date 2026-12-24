#!/usr/bin/env python3

from pathlib import Path
import re
import sys


PRESERVE_CONTRIBUTIONS = (
    "\n.c{animation:none!important}"
    ".s{clip-path:url(#snake-empty-cells)!important}"
    ".u{display:none!important}\n"
)
CONTRIBUTION_CELL = re.compile(
    r'<rect class="c" x="([^"]+)" y="([^"]+)"[^>]*/>'
)
SVG_NAMES = (
    "github-contribution-grid-snake.svg",
    "github-contribution-grid-snake-dark.svg",
)


def preserve_contributions(source: Path, destination: Path) -> None:
    svg = source.read_text()
    if svg.count("</style>") != 1:
        raise ValueError(f"{source} must contain exactly one SVG style block")
    if svg.count("</svg>") != 1:
        raise ValueError(f"{source} must contain exactly one SVG root element")

    empty_cells = CONTRIBUTION_CELL.findall(svg)
    if not empty_cells:
        raise ValueError(f"{source} contains no empty contribution cells")

    clip_path = "".join(
        f"M{x} {y}h12v12h-12z" for x, y in empty_cells
    )
    svg = svg.replace(
        "</style>", f"{PRESERVE_CONTRIBUTIONS}</style>", 1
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
