import sqlite3
from contextlib import closing
from pathlib import Path

from src.storage.database import DEFAULT_DATABASE_PATH


class AnimalRepository:

    def __init__(
        self,
        database_path: str | Path = DEFAULT_DATABASE_PATH,
    ):
        self.database_path = Path(database_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def add_animal(
        self,
        *,
        tag_number: str,
        name: str,
        species: str,
        sex: str,
        birth_date: str,
        status: str = "active",
    ) -> int:

        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO animals (
                        tag_number,
                        name,
                        species,
                        sex,
                        birth_date,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        tag_number,
                        name,
                        species,
                        sex,
                        birth_date,
                        status,
                    ),
                )
                animal_id = cursor.lastrowid

        return animal_id

    def list_animals(self) -> list[dict]:

        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    tag_number,
                    name,
                    species,
                    sex,
                    birth_date,
                    status
                FROM animals
                ORDER BY id
                """
            ).fetchall()

            return [dict(row) for row in rows]
    def get_animal(self, animal_id: int) -> dict | None:

        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    tag_number,
                    name,
                    species,
                    sex,
                    birth_date,
                    status
                FROM animals
                WHERE id = ?
                """,
                (animal_id,),
            ).fetchone()

            return dict(row) if row is not None else None

    def update_animal(
        self,
        animal_id: int,
        *,
        tag_number: str,
        name: str,
        species: str,
        sex: str,
        birth_date: str,
        status: str,
    ) -> bool:

        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    UPDATE animals
                    SET
                        tag_number = ?,
                        name = ?,
                        species = ?,
                        sex = ?,
                        birth_date = ?,
                        status = ?
                    WHERE id = ?
                    """,
                    (
                        tag_number,
                        name,
                        species,
                        sex,
                        birth_date,
                        status,
                        animal_id,
                    ),
                )
                updated = cursor.rowcount > 0

        return updated

    def delete_animal(self, animal_id: int) -> bool:
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM animals WHERE id = ?",
                    (animal_id,),
                )
                deleted = cursor.rowcount > 0

        return deleted