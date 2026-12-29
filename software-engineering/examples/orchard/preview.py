"""Synthetic CSV preview. Run beside the demo importer in a disposable project."""
import json
import sys

from importer import load


def preview(lines):
    ids = [row.get("id") for row in load(lines)]
    if not all(ids):
        raise ValueError("missing id")
    return ids


def main():
    try:
        ids = preview(sys.stdin)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(ids))
    return 0


if __name__ == "__main__":
    sys.exit(main())
