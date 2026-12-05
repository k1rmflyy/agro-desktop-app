"""Хранение суточных надоев животных."""

import math
import sqlite3
from pathlib import Path

from src.storage.database import DEFAULT_DATABASE_PATH
from src.storage.connection import connect_database, validate_date


class MilkRepository:
    def __init__(self, database_path: str | Path = DEFAULT_DATABASE_PATH):
        self.database_path = Path(database_path)

    @staticmethod
    def _validate(connection, animal_id, record_date, liters):
        validate_date(record_date)
        if not isinstance(liters, (int, float)) or not math.isfinite(liters) or liters <= 0:
            raise ValueError("Количество молока должно быть положительным конечным числом")
        animal = connection.execute("SELECT sex FROM animals WHERE id = ?", (animal_id,)).fetchone()
        if animal is None:
            raise sqlite3.IntegrityError("Животное не найдено")
        if animal['sex'] != 'female':
            raise ValueError("Надои регистрируются только для самок")

    def add_milk_record(self, *, animal_id: int, record_date: str, liters: float) -> int:
        with connect_database(self.database_path) as connection:
            self._validate(connection, animal_id, record_date, liters)
            cursor = connection.execute(
                "INSERT INTO milk_records (animal_id, record_date, liters) VALUES (?, ?, ?)",
                (animal_id, record_date, liters),
            )
            return cursor.lastrowid

    def list_milk_records(self, animal_id: int | None = None) -> list[dict]:
        query = "SELECT id, animal_id, record_date, liters FROM milk_records"
        parameters = ()
        if animal_id is not None:
            query += " WHERE animal_id = ?"
            parameters = (animal_id,)
        query += " ORDER BY record_date, id"
        with connect_database(self.database_path) as connection:
            return [dict(row) for row in connection.execute(query, parameters)]

    def update_milk_record(self, record_id: int, *, animal_id: int,
                           record_date: str, liters: float) -> bool:
        with connect_database(self.database_path) as connection:
            if connection.execute("SELECT id FROM milk_records WHERE id = ?", (record_id,)).fetchone() is None:
                return False
            self._validate(connection, animal_id, record_date, liters)
            cursor = connection.execute(
                "UPDATE milk_records SET animal_id = ?, record_date = ?, liters = ? WHERE id = ?",
                (animal_id, record_date, liters, record_id),
            )
            return cursor.rowcount > 0

    def delete_milk_record(self, record_id: int) -> bool:
        with connect_database(self.database_path) as connection:
            return connection.execute("DELETE FROM milk_records WHERE id = ?", (record_id,)).rowcount > 0
