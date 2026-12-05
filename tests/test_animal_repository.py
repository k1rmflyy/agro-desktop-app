import tempfile
import unittest
from pathlib import Path

from src.storage.database import initialize_database
from src.storage.animal_repository import AnimalRepository


class AnimalRepositoryTests(unittest.TestCase):
    def test_added_animal_is_saved_and_can_be_read(self):

        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "farm.db"
            initialize_database(database_path)

            repository = AnimalRepository(database_path)

            animal_id = repository.add_animal(
                tag_number="COW-001",
                name="Бурёнка",
                species="корова",
                sex="female",
                birth_date="2022-03-15",
                status="active",
            )

            self.assertIsInstance(animal_id, int)
            self.assertGreater(animal_id, 0)

            # Другой экземпляр читает данные из той же базы.
            another_repository = AnimalRepository(database_path)
            animals = another_repository.list_animals()

            self.assertEqual(len(animals), 1)
            self.assertEqual(
                animals[0],
                {
                    "id": animal_id,
                    "tag_number": "COW-001",
                    "name": "Бурёнка",
                    "species": "корова",
                    "sex": "female",
                    "birth_date": "2022-03-15",
                    "status": "active",
                },
            )

    def test_empty_database_returns_empty_list(self):

        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "farm.db"
            initialize_database(database_path)

            repository = AnimalRepository(database_path)

            self.assertEqual(repository.list_animals(), [])


if __name__ == "__main__":
    unittest.main()