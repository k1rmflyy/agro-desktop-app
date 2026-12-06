import tempfile
import unittest
from pathlib import Path

from src.services.farm_service import FarmService
from src.storage.database import initialize_database


class FarmTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "farm.db"
        initialize_database(self.path)
        self.farm = FarmService(self.path)
        self.cow = dict(tag_number=" К-1 ", name="Марта", species="корова",
                        sex="female", birth_date="2022-01-01")
        self.key = self.farm.save_animal(self.cow)
        self.milk = dict(animal_id=self.key, record_date="2026-12-01", liters="1,5")
        self.visit = dict(animal_id=self.key, procedure_date="2026-12-01", title="Осмотр")

    def test_search_and_species_together(self):
        self.farm.save_animal(dict(self.cow, tag_number="К-2", species="коза"))
        self.farm.save_animal(dict(self.cow, tag_number="К-3", name="Зорька"))
        for query in (" мАр ", "к-1"):
            rows = self.farm.list_animals(query, "корова")
            self.assertEqual([row["id"] for row in rows], [self.key])
        self.assertEqual(len(self.farm.list_animals()), 3)

    def test_invalid_animal_does_not_overwrite(self):
        for changes in ({"species": "кот"}, {"tag_number": " "}, {"birth_date": "2026-02-30"},
                        {"status": "lost"}, {"sex": ""}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.farm.save_animal(dict(self.cow, **changes), self.key)
        self.assertEqual(FarmService(self.path).animal(self.key)["tag_number"], "К-1")
        with self.assertRaisesRegex(ValueError, "Бирочный"):
            self.farm.save_animal(self.cow)

    def test_history_lifecycle(self):
        milk_id = self.farm.save_milk(self.milk)
        visit_id = self.farm.save_procedure(self.visit)
        self.assertTrue(self.farm.save_milk(dict(self.milk, liters=3), milk_id))
        self.assertTrue(self.farm.save_procedure(dict(self.visit, title="Повторный осмотр"), visit_id))
        self.assertEqual(self.farm.list_procedures(self.key)[0]["title"], "Повторный осмотр")
        other = self.farm.save_animal(dict(self.cow, tag_number="К-2"))
        self.farm.save_milk(dict(self.milk, animal_id=other, liters=10))
        self.farm.save_milk(dict(self.milk, animal_id=other, record_date="2026-12-02"))
        self.assertEqual(self.farm.list_procedures(other), [])
        self.assertEqual(self.farm.summary("2026-12-01", "2026-12-01", self.key)["total_milk_liters"], 3)
        self.assertEqual(self.farm.summary("2026-12-02", "", self.key)["total_milk_liters"], 0)
        with self.assertRaisesRegex(ValueError, "пол"):
            self.farm.save_animal(dict(self.cow, sex="male"), self.key)
        self.farm.save_animal(dict(self.cow, status="archived"), self.key)
        with self.assertRaisesRegex(ValueError, "архив"):
            self.farm.delete_animal(self.key)
        self.farm.delete_milk(milk_id)
        with self.assertRaisesRegex(ValueError, "архив"):
            self.farm.delete_animal(self.key)
        self.farm.delete_procedure(visit_id)
        self.assertTrue(self.farm.delete_animal(self.key))
        with self.assertRaises(ValueError):
            self.farm.delete_animal(self.key)

    def test_invalid_records_and_missing_references(self):
        for value in (0, -1, "NaN", "inf", True, "", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.farm.save_milk(dict(self.milk, liters=value))
        for changes in ({"animal_id": 999}, {"title": " "}, {"procedure_date": "2026-02-30"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.farm.save_procedure(dict(self.visit, **changes))
        self.farm.save_milk(self.milk)
        with self.assertRaisesRegex(ValueError, "уже записан"):
            self.farm.save_milk(self.milk)
        self.assertEqual(self.farm.list_milk(self.key)[0]["liters"], 1.5)
