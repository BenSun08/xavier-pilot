"""Synthetic source excerpt. The packaged UI is outside this fixture."""
import csv


def load(lines):
    return list(csv.DictReader(lines))


def launch():
    from import_view import open_window
    return open_window(load)
