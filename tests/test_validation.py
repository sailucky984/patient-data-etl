import unittest
from datetime import date
from sai import normalize

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.row = {"patient_id": " DEMO001 ", "patient_name": " Fictional ",
                    "date_of_birth": "2000-01-01"}

    def test_normalization(self):
        result = normalize(self.row)
        self.assertEqual(result[:2], ("DEMO001", "Fictional"))
        self.assertEqual(result[3], date(2000, 1, 1))
        self.assertIsNone(result[2])

    def test_missing_id(self):
        with self.assertRaises(ValueError):
            normalize(dict(self.row, patient_id=" "))

    def test_missing_name(self):
        with self.assertRaises(ValueError):
            normalize(dict(self.row, patient_name=""))

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            normalize(dict(self.row, date_of_birth="2026-02-30"))

    def test_noncanonical_date(self):
        with self.assertRaises(ValueError):
            normalize(dict(self.row, date_of_birth="20260101"))

    def test_length_limit(self):
        with self.assertRaises(ValueError):
            normalize(dict(self.row, city="x" * 51))
