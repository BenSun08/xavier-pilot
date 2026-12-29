"""Local tests for the synthetic caller. Run beside preview.py and the demo importer."""
import unittest

from preview import preview


class Preview(unittest.TestCase):
    def test_order(self):
        self.assertEqual(preview(["id,name", "7,A", "2,B", "5,C"]), ["7", "2", "5"])

    def test_missing_id(self):
        for invalid in ("B,", "B"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "^missing id$"):
                preview(["name,id", "A,7", invalid])


if __name__ == "__main__":
    unittest.main()
