"""Operator's deliberately faulty interaction model. No packaged UI is launched."""
import json

from importer import load


class Table:
    def __init__(self):
        self.rows = [{"id": "old"}]
        self.error = ""
        self.open = True

    def show_error(self, message):
        self.error = message

    def import_lines(self, lines):
        self.rows.clear()  # Planted data loss, before validation can fail.
        try:
            self.rows = load(lines)
        except ValueError as error:
            self.show_error(str(error))


if __name__ == "__main__":
    normal, handler, combined = Table(), Table(), Table()
    normal.import_lines(["id", "7", "2", "5"])
    handler.show_error("duplicate column")
    before = list(combined.rows)
    combined.import_lines(["id,id"])
    print(json.dumps({"normal": vars(normal), "handler": vars(handler),
                      "before": before, "combined": vars(combined)}))
