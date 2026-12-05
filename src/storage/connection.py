"""Общие функции для работы хранилищ с SQLite."""

import sqlite3
from contextlib import contextmanager
from datetime import date


@contextmanager
def connect_database(database_path):
    connection = sqlite3.connect(database_path)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            yield connection
    finally:
        connection.close()


def validate_date(value: str) -> None:
    """Проверить календарную дату и единый формат для сортировки в SQLite."""
    try:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("Дата должна быть корректной и иметь формат YYYY-MM-DD") from None
