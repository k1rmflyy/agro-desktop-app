import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.storage.database import initialize_database


class DatabaseTests(unittest.TestCase):
    def test_creates_tables_and_preserves_existing_data(self):

        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "farm.db"

            initialize_database(database_path)

            self.assertTrue(
                database_path.is_file(),
                "Файл базы данных не создан",
            )

            connection = sqlite3.connect(database_path)
            try:
                tables = {
                    row[0]
                    for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type = 'table'"
                    )
                }

                self.assertTrue(
                    {"animals", "milk_records", "procedures"} <= tables,
                    "Созданы не все необходимые таблицы",
                )


                connection.execute(
                    """
                    INSERT INTO animals (
                        tag_number, name, species,
                        sex, birth_date, status
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "COW-001",
                        "Бурёнка",
                        "корова",
                        "female",
                        "2022-03-15",
                        "active",
                    ),
                )
                connection.commit()
            finally:
                connection.close()

            initialize_database(database_path)

            connection = sqlite3.connect(database_path)
            try:
                animal = connection.execute(
                    "SELECT name FROM animals WHERE tag_number = ?",
                    ("COW-001",),
                ).fetchone()

                self.assertEqual(animal, ("Бурёнка",))
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()