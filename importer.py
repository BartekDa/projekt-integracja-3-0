"""Import danych kursantów z CSV do SQLite."""

import csv
import re
import sqlite3
import sys
from contextlib import closing
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent
HEADER = "source_id first_name last_name email course_category status registered_at".split()
UPSERT = """
    INSERT INTO students (source_id, first_name, last_name, email,
                          course_category, status, registered_at)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(source_id) DO UPDATE SET
        first_name = excluded.first_name, last_name = excluded.last_name,
        email = excluded.email, course_category = excluded.course_category,
        status = excluded.status, registered_at = excluded.registered_at,
        imported_at = CURRENT_TIMESTAMP
"""


def import_students(csv_path, database_path):
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, delimiter=";", strict=True)
        if next(reader, None) != HEADER:
            raise ValueError("Niepoprawny nagłówek CSV.")

        students = {}
        for row in reader:
            if len(row) != len(HEADER) or not all(value.strip() for value in row):
                raise ValueError(f"Wiersz {reader.line_num}: niepoprawne lub puste pola.")
            source_id, first, last, email, category, status, registered = map(str.strip, row)
            if source_id in students:
                raise ValueError(f"Wiersz {reader.line_num}: powtórzony identyfikator.")
            if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
                raise ValueError(f"Wiersz {reader.line_num}: niepoprawny e-mail.")
            students[source_id] = (
                source_id, first, last, email.lower(), category.upper(),
                status.lower(), date.fromisoformat(registered).isoformat(),
            )

    if not students:
        raise ValueError("Plik CSV nie zawiera danych.")

    with closing(sqlite3.connect(database_path)) as database:
        database.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        with database:
            database.executemany(UPSERT, students.values())
    return len(students)


if __name__ == "__main__":
    try:
        count = import_students(ROOT / "data/students.csv", ROOT / "data/integration.db")
        print(f"Zaimportowano rekordy: {count}.")
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        sys.exit(f"Błąd importu: {error}")
