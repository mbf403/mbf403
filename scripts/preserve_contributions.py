#!/usr/bin/env python3

from pathlib import Path
import sys


KEEP_CELLS_VISIBLE = "\n.c{animation:none!important}\n"
SVG_NAMES = (
    "github-contribution-grid-snake.svg",
    "github-contribution-grid-snake-dark.svg",
)


def preserve_contributions(source: Path, destination: Path) -> None:
    svg = source.read_text()
    if svg.count("</style>") != 1:
        raise ValueError(f"{source} must contain exactly one SVG style block")

    svg = svg.replace("</style>", f"{KEEP_CELLS_VISIBLE}</style>", 1)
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
