import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.storage.database import initialize_database
from src.storage.animal_repository import AnimalRepository


class AnimalCrudTests(unittest.TestCase):
    def setUp(self):

        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)

        self.database_path = Path(temporary_directory.name) / "farm.db"
        initialize_database(self.database_path)

        self.repository = AnimalRepository(self.database_path)
        self.animal_id = self.repository.add_animal(
            tag_number="COW-001",
            name="Бурёнка",
            species="корова",
            sex="female",
            birth_date="2022-03-15",
            status="active",
        )

    def test_get_animal_by_id(self):
        animal = self.repository.get_animal(self.animal_id)

        self.assertIsNotNone(animal)
        self.assertEqual(animal["id"], self.animal_id)
        self.assertEqual(animal["name"], "Бурёнка")

    def test_get_missing_animal_returns_none(self):
        self.assertIsNone(self.repository.get_animal(999999))

    def test_update_animal_is_saved(self):
        updated = self.repository.update_animal(
            self.animal_id,
            tag_number="COW-002",
            name="Зорька",
            species="корова",
            sex="female",
            birth_date="2022-03-15",
            status="archived",
        )

        self.assertTrue(updated)

        another_repository = AnimalRepository(self.database_path)
        animal = another_repository.get_animal(self.animal_id)

        self.assertEqual(animal["tag_number"], "COW-002")
        self.assertEqual(animal["name"], "Зорька")
        self.assertEqual(animal["status"], "archived")

    def test_update_missing_animal_returns_false(self):
        updated = self.repository.update_animal(
            999999,
            tag_number="COW-999",
            name="Нет такого животного",
            species="корова",
            sex="female",
            birth_date="2022-03-15",
            status="active",
        )

        self.assertFalse(updated)

    def test_delete_animal_without_related_records(self):
        deleted = self.repository.delete_animal(self.animal_id)

        self.assertTrue(deleted)

        another_repository = AnimalRepository(self.database_path)
        self.assertIsNone(
            another_repository.get_animal(self.animal_id)
        )

    def test_delete_missing_animal_returns_false(self):
        self.assertFalse(self.repository.delete_animal(999999))

    def test_cannot_delete_animal_with_milk_records(self):
        connection = sqlite3.connect(self.database_path)
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute(
                """
                INSERT INTO milk_records (
                    animal_id, record_date, liters
                )
                VALUES (?, ?, ?)
                """,
                (self.animal_id, "2026-12-01", 12.5),
            )
            connection.commit()
        finally:
            connection.close()

        with self.assertRaises(sqlite3.IntegrityError):
            self.repository.delete_animal(self.animal_id)

        # После отказа животное должно остаться в базе.
        self.assertIsNotNone(
            self.repository.get_animal(self.animal_id)
        )


if __name__ == "__main__":
    unittest.main()