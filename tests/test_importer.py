import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from importer import import_students


HEADER = "source_id;first_name;last_name;email;course_category;status;registered_at\n"
ANNA = "1;Anna;Kowalska;anna@example.com;B;active;2026-10-15"
JAN = "2;Jan;Nowak;jan@example.com;A;active;2026-10-15"


class ImporterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.csv = Path(directory.name) / "students.csv"
        self.database = Path(directory.name) / "integration.db"

    def run_import(self, *rows):
        self.csv.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")
        return import_students(self.csv, self.database)

    def saved_students(self):
        with closing(sqlite3.connect(self.database)) as database:
            return database.execute(
                "SELECT source_id, status FROM students ORDER BY source_id"
            ).fetchall()

    def test_imports_valid_csv(self):
        self.assertEqual(self.run_import(ANNA, JAN), 2)
        self.assertEqual(self.saved_students(), [("1", "active"), ("2", "active")])

    def test_updates_existing_record(self):
        self.run_import(ANNA)
        self.run_import(ANNA.replace("active", "completed"))
        self.assertEqual(self.saved_students(), [("1", "completed")])

    def test_rejects_invalid_email(self):
        with self.assertRaisesRegex(ValueError, "e-mail"):
            self.run_import(ANNA.replace("anna@example.com", "zly-adres"))
        self.assertFalse(self.database.exists())

    def test_rejects_duplicate_id(self):
        with self.assertRaisesRegex(ValueError, "powtórzony identyfikator"):
            self.run_import(ANNA, ANNA)

    def test_rolls_back_after_database_error(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.run_import(ANNA, JAN.replace("jan@example.com", "anna@example.com"))
        self.assertEqual(self.saved_students(), [])
