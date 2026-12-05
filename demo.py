"""Демонстрация хранилища без интерфейса. Запуск: python demo.py."""

import argparse
import sqlite3
from pathlib import Path

from src.storage.database import PROJECT_ROOT, initialize_database
from src.storage.connection import connect_database
from src.storage.animal_repository import AnimalRepository
from src.storage.milk_repository import MilkRepository
from src.storage.procedure_repository import ProcedureRepository
from src.services.report_service import ReportService

DEMO_DATABASE_PATH = PROJECT_ROOT / 'data' / 'demo.db'


def seed_demo(database_path=DEMO_DATABASE_PATH) -> bool:
    """Заполнить только пустую базу. Существующие данные не изменять."""
    initialize_database(database_path)
    with connect_database(database_path) as connection:
        connection.execute('BEGIN IMMEDIATE')
        if connection.execute('SELECT COUNT(*) FROM animals').fetchone()[0]:
            return False
        animals = [
            ('DEMO-001', 'Бурёнка', 'корова'), ('DEMO-002', 'Зорька', 'корова'),
            ('DEMO-003', 'Милка', 'корова'), ('DEMO-004', 'Майка', 'корова'),
            ('DEMO-005', 'Ромашка', 'корова'), ('DEMO-006', 'Белка', 'корова'),
            ('DEMO-007', 'Марта', 'коза'), ('DEMO-008', 'Даша', 'коза'),
            ('DEMO-009', 'Дымка', 'овца'), ('DEMO-010', 'Облачко', 'овца'),
        ]
        ids = []
        for tag, name, species in animals:
            cursor = connection.execute(
                "INSERT INTO animals (tag_number, name, species, sex, birth_date, status) "
                "VALUES (?, ?, ?, 'female', '2022-03-15', 'active')", (tag, name, species)
            )
            ids.append(cursor.lastrowid)
        connection.executemany(
            'INSERT INTO milk_records (animal_id, record_date, liters) VALUES (?, ?, ?)',
            [(ids[0], '2026-12-01', 18.5), (ids[1], '2026-12-01', 20), (ids[6], '2026-12-02', 3)],
        )
        connection.executemany(
            'INSERT INTO procedures (animal_id, procedure_date, title, notes) VALUES (?, ?, ?, ?)',
            [(ids[0], '2026-12-01', 'Осмотр', 'Учебная запись'),
             (ids[6], '2026-12-02', 'Осмотр', 'Учебная запись')],
        )
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description='Демонстрация учёта животных без QML')
    parser.add_argument('--database', type=Path, default=DEMO_DATABASE_PATH)
    args = parser.parse_args()
    try:
        created = seed_demo(args.database)
        print('Добавлены учебные данные.' if created else 'Открыта существующая база, данные не изменены.')
        print(f'База: {args.database.resolve()}')
        animals = AnimalRepository(args.database).list_animals()
        for animal in animals:
            print(f"{animal['tag_number']}: {animal['name']} ({animal['species']})")
        summary = ReportService(args.database).get_summary()
        print(f"Животных на учёте: {summary['active_animals']}")
        print(f"Общий надой: {summary['total_milk_liters']} л")
        print(f"Процедур: {summary['procedure_count']}")
        if animals:
            animal_id = animals[0]['id']
            print('Надои первого животного:', MilkRepository(args.database).list_milk_records(animal_id))
            print('Процедуры первого животного:', ProcedureRepository(args.database).list_procedures(animal_id))
    except (sqlite3.Error, OSError, ValueError) as error:
        print(f'Не удалось открыть или заполнить базу: {error}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
