import sys

from workshop.inventory import create_inventory
from workshop.reporting import format_inventory


def main(argv: list[str] | None = None) -> int:
    """Print an inventory report or help and return a status code."""
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        print(format_inventory(create_inventory()))
        return 0
    if argv in (["--help"], ["-h"]):
        print("Usage: python -m workshop.cli [--help]")
        return 0

    print("Error: unsupported arguments", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
