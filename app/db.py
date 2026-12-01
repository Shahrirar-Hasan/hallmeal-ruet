"""SQLite persistence for HallMeal."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS students(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
  roll TEXT NOT NULL UNIQUE, category TEXT NOT NULL DEFAULT 'regular');
CREATE TABLE IF NOT EXISTS menu(
  id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL,
  meal_type TEXT NOT NULL, item TEXT NOT NULL, price REAL NOT NULL);
CREATE TABLE IF NOT EXISTS bookings(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES students(id),
  menu_id INTEGER NOT NULL REFERENCES menu(id),
  UNIQUE(student_id, menu_id));
CREATE TABLE IF NOT EXISTS payments(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES students(id),
  month TEXT NOT NULL, amount REAL NOT NULL, ref TEXT NOT NULL);
"""


def connect(path=":memory:"):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn
