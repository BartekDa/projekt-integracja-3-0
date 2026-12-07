PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    source_id TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    course_category TEXT NOT NULL CHECK (
        course_category IN ('A', 'A1', 'A2', 'AM', 'B', 'B1', 'BE', 'C', 'C1', 'CE', 'D', 'D1', 'T')
    ),
    status TEXT NOT NULL CHECK (status IN ('active', 'completed', 'cancelled')),
    registered_at TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_students_status ON students(status);
