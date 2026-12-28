import unittest

from importer import load


class CsvInputs(unittest.TestCase):
    def test_order(self):
        self.assertEqual(load(["id", "B", "A"]), [{"id": "B"}, {"id": "A"}])

    def test_header_only(self):
        self.assertEqual(load(["id"]), [])


if __name__ == "__main__":
    unittest.main()
