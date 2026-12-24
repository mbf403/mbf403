#!/usr/bin/env python3

from pathlib import Path
import sys


KEEP_CELLS_VISIBLE = "\n.c{animation:none!important}\n"


def preserve_contributions(path: Path) -> None:
    svg = path.read_text()
    if svg.count("</style>") != 1:
        raise ValueError(f"{path} must contain exactly one SVG style block")

    svg = svg.replace("</style>", f"{KEEP_CELLS_VISIBLE}</style>", 1)
    path.chmod(path.stat().st_mode | 0o200)
    path.write_text(svg)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Pass one or more generated SVG paths")

    for argument in sys.argv[1:]:
        preserve_contributions(Path(argument))


if __name__ == "__main__":
    main()
