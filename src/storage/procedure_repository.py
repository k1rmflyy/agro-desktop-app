"""Хранение ветеринарных процедур."""

from pathlib import Path

from src.storage.database import DEFAULT_DATABASE_PATH
from src.storage.connection import connect_database, validate_date


class ProcedureRepository:
    def __init__(self, database_path: str | Path = DEFAULT_DATABASE_PATH):
        self.database_path = Path(database_path)

    @staticmethod
    def _validate(procedure_date, title):
        validate_date(procedure_date)
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Введите название процедуры")

    def add_procedure(self, *, animal_id: int, procedure_date: str,
                      title: str, notes: str = '') -> int:
        self._validate(procedure_date, title)
        with connect_database(self.database_path) as connection:
            cursor = connection.execute(
                "INSERT INTO procedures (animal_id, procedure_date, title, notes) VALUES (?, ?, ?, ?)",
                (animal_id, procedure_date, title, notes),
            )
            return cursor.lastrowid

    def list_procedures(self, animal_id: int | None = None) -> list[dict]:
        query = "SELECT id, animal_id, procedure_date, title, notes FROM procedures"
        parameters = ()
        if animal_id is not None:
            query += " WHERE animal_id = ?"
            parameters = (animal_id,)
        query += " ORDER BY procedure_date, id"
        with connect_database(self.database_path) as connection:
            return [dict(row) for row in connection.execute(query, parameters)]

    def update_procedure(self, procedure_id: int, *, animal_id: int,
                         procedure_date: str, title: str, notes: str = '') -> bool:
        with connect_database(self.database_path) as connection:
            if connection.execute("SELECT id FROM procedures WHERE id = ?", (procedure_id,)).fetchone() is None:
                return False
            self._validate(procedure_date, title)
            cursor = connection.execute(
                "UPDATE procedures SET animal_id = ?, procedure_date = ?, title = ?, notes = ? WHERE id = ?",
                (animal_id, procedure_date, title, notes, procedure_id),
            )
            return cursor.rowcount > 0

    def delete_procedure(self, procedure_id: int) -> bool:
        with connect_database(self.database_path) as connection:
            return connection.execute("DELETE FROM procedures WHERE id = ?", (procedure_id,)).rowcount > 0
