"""AC1 and AC2 for the disposable loader exercise. Run beside the copied importer."""
import csv
import unittest

from importer import load


class ValidRows(unittest.TestCase):
    def test_sequence(self):
        self.assertEqual(load(["id,name", "7,A", "2,B", "5,C"]), [
            {"id": "7", "name": "A"}, {"id": "2", "name": "B"}, {"id": "5", "name": "C"},
        ])

    def test_distinct_names(self):
        self.assertEqual(load(["Name,name, name", "A,B,C"]), [{"Name": "A", "name": "B", " name": "C"}])
        self.assertEqual(load(["é,e\u0301", "A,B"]), [{"é": "A", "e\u0301": "B"}])

    def test_empty_file(self):
        self.assertEqual(load([]), [])


class Duplicates(unittest.TestCase):
    def reject(self, lines):
        with self.assertRaises(ValueError) as error:
            load(lines)
        self.assertEqual(str(error.exception), "duplicate column")

    def test_populated(self):
        self.reject(["id,name,name", "7,甲,乙"])

    def test_header_only(self):
        self.reject(["id,id"])

    def test_quoted_nonadjacent(self):
        self.reject(['"name",id,name', "甲,7,乙"])

    def test_oversized_field(self):
        self.reject(["id,id", "7," + "x" * (csv.field_size_limit() + 1)])

    def test_before_reading_data(self):
        def guarded():
            yield "id,id"
            self.fail("read a data row before rejecting duplicate columns")

        self.reject(guarded())


if __name__ == "__main__":
    unittest.main()
