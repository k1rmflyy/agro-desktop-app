import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.storage.database import initialize_database
from src.storage.animal_repository import AnimalRepository
from src.storage.milk_repository import MilkRepository
from src.storage.procedure_repository import ProcedureRepository
from src.services.report_service import ReportService
from demo import seed_demo


class RecordsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'farm.db'
        initialize_database(self.path)
        self.animals = AnimalRepository(self.path)
        self.a = self.animals.add_animal(tag_number='A', name='Бурёнка',
            species='корова', sex='female', birth_date='2022-01-01')
        self.b = self.animals.add_animal(tag_number='B', name='Бык',
            species='корова', sex='male', birth_date='2022-01-01')
        self.milk = MilkRepository(self.path)
        self.procedures = ProcedureRepository(self.path)

    def test_milk_crud_persistence_and_filter(self):
        key = self.milk.add_milk_record(animal_id=self.a, record_date='2026-12-01', liters=12)
        self.assertEqual(self.milk.list_milk_records(self.b), [])
        self.assertTrue(self.milk.update_milk_record(key, animal_id=self.a,
            record_date='2026-12-02', liters=15))
        rows = MilkRepository(self.path).list_milk_records(self.a)
        self.assertEqual([(r['id'], r['liters'], r['record_date']) for r in rows],
            [(key, 15, '2026-12-02')])
        self.assertTrue(self.milk.delete_milk_record(key))
        self.assertFalse(self.milk.delete_milk_record(key))
        self.assertFalse(self.milk.update_milk_record(key, animal_id=self.a,
            record_date='2026-12-02', liters=15))
        self.assertEqual(self.milk.list_milk_records(), [])

    def test_invalid_milk_rejected_and_previous_record_preserved(self):
        key = self.milk.add_milk_record(animal_id=self.a, record_date='2026-12-01', liters=12)
        for changes in ({'liters': 0}, {'liters': float('inf')},
                        {'record_date': '2026-02-30'}, {'animal_id': self.b},
                        {'animal_id': 99999}):
            values = dict(animal_id=self.a, record_date='2026-12-01', liters=12)
            values.update(changes)
            with self.subTest(changes=changes):
                with self.assertRaises((ValueError, sqlite3.IntegrityError)):
                    self.milk.update_milk_record(key, **values)
        with self.assertRaises(sqlite3.IntegrityError):
            self.milk.add_milk_record(animal_id=self.a, record_date='2026-12-01', liters=13)
        self.assertEqual(self.milk.list_milk_records()[0]['liters'], 12)

    def test_procedure_crud_and_delete_protection(self):
        key = self.procedures.add_procedure(animal_id=self.a,
            procedure_date='2026-12-01', title='Осмотр', notes='Плановый')
        self.assertEqual(self.procedures.list_procedures(self.b), [])
        with self.assertRaises(sqlite3.IntegrityError):
            self.animals.delete_animal(self.a)
        self.assertTrue(self.procedures.update_procedure(key, animal_id=self.a,
            procedure_date='2026-12-02', title='Повторный осмотр', notes='Без замечаний'))
        row = ProcedureRepository(self.path).list_procedures(self.a)[0]
        self.assertEqual((row['title'], row['notes']), ('Повторный осмотр', 'Без замечаний'))
        self.assertTrue(self.procedures.delete_procedure(key))
        self.assertFalse(self.procedures.delete_procedure(key))
        self.assertFalse(self.procedures.update_procedure(key, animal_id=self.a,
            procedure_date='2026-12-02', title='Осмотр'))
        self.assertTrue(self.animals.delete_animal(self.a))

    def test_invalid_procedure_rejected(self):
        for changes in ({'animal_id': 99999}, {'title': '  '},
                        {'procedure_date': '2026-02-30'}):
            values = dict(animal_id=self.a, procedure_date='2026-12-01', title='Осмотр')
            values.update(changes)
            with self.subTest(changes=changes):
                with self.assertRaises((ValueError, sqlite3.IntegrityError)):
                    self.procedures.add_procedure(**values)
        self.assertEqual(self.procedures.list_procedures(), [])

    def test_report_boundaries_archived_history_and_animal_filter(self):
        for day, liters in [('2026-11-30', 100), ('2026-12-01', 10), ('2026-12-02', 20)]:
            self.milk.add_milk_record(animal_id=self.a, record_date=day, liters=liters)
        self.procedures.add_procedure(animal_id=self.a, procedure_date='2026-12-02', title='Осмотр')
        self.procedures.add_procedure(animal_id=self.b, procedure_date='2026-12-03', title='Осмотр')
        self.animals.update_animal(self.a, tag_number='A', name='Бурёнка',
            species='корова', sex='female', birth_date='2022-01-01', status='archived')
        report = ReportService(self.path)
        result = report.get_summary('2026-12-01', '2026-12-02')
        self.assertEqual(result, dict(active_animals=1, animals_by_species={'корова': 1},
            total_milk_liters=30.0, procedure_count=1))
        self.assertEqual(report.get_summary('2026-12-01', '2026-12-02', self.b)['total_milk_liters'], 0)
        with self.assertRaises(ValueError):
            report.get_summary('2026-12-03', '2026-12-01')

    def test_demo_repeat_does_not_duplicate_or_change_data(self):
        demo_path = self.path.parent / 'demo.db'
        self.assertTrue(seed_demo(demo_path))
        self.assertFalse(seed_demo(demo_path))
        self.assertEqual(len(AnimalRepository(demo_path).list_animals()), 10)
        self.assertEqual(ReportService(demo_path).get_summary(), dict(
            active_animals=10, animals_by_species={'корова': 6, 'коза': 2, 'овца': 2},
            total_milk_liters=41.5, procedure_count=2))
        self.assertFalse(seed_demo(self.path))
        self.assertEqual(len(self.animals.list_animals()), 2)

    def test_corrupt_database_is_not_overwritten(self):
        broken = self.path.parent / 'broken.db'
        broken.write_bytes(b'not a sqlite database')
        with self.assertRaises(sqlite3.DatabaseError):
            seed_demo(broken)
        self.assertEqual(broken.read_bytes(), b'not a sqlite database')
