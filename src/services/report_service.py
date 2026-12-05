"""Расчёт показателей по текущим данным базы."""

from pathlib import Path

from src.storage.database import DEFAULT_DATABASE_PATH
from src.storage.connection import connect_database, validate_date


class ReportService:
    def __init__(self, database_path: str | Path = DEFAULT_DATABASE_PATH):
        self.database_path = Path(database_path)

    def get_summary(self, date_from: str | None = None, date_to: str | None = None,
                    animal_id: int | None = None) -> dict:
        """Границы дат включены. animal_id ограничивает надои и процедуры.

        Численность животных всегда относится ко всему текущему поголовью.
        История выбывших животных сохраняется в расчётах.
        """
        for value in (date_from, date_to):
            if value is not None:
                validate_date(value)
        if date_from is not None and date_to is not None and date_from > date_to:
            raise ValueError("Начало периода не может быть позже окончания")

        def conditions(column):
            clauses, parameters = [], []
            if date_from is not None:
                clauses.append(f"{column} >= ?")
                parameters.append(date_from)
            if date_to is not None:
                clauses.append(f"{column} <= ?")
                parameters.append(date_to)
            if animal_id is not None:
                clauses.append("animal_id = ?")
                parameters.append(animal_id)
            return (" WHERE " + " AND ".join(clauses) if clauses else ""), parameters

        with connect_database(self.database_path) as connection:
            # Одна согласованная версия данных для всех показателей.
            connection.execute("BEGIN")
            species = dict(connection.execute(
                "SELECT species, COUNT(*) FROM animals WHERE status = 'active' GROUP BY species"
            ).fetchall())
            milk_where, milk_parameters = conditions('record_date')
            total_milk = connection.execute(
                "SELECT COALESCE(SUM(liters), 0) FROM milk_records" + milk_where, milk_parameters
            ).fetchone()[0]
            procedure_where, procedure_parameters = conditions('procedure_date')
            procedure_count = connection.execute(
                "SELECT COUNT(*) FROM procedures" + procedure_where, procedure_parameters
            ).fetchone()[0]
        return dict(active_animals=sum(species.values()), animals_by_species=species,
                    total_milk_liters=round(float(total_milk), 2), procedure_count=procedure_count)
