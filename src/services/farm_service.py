from dataclasses import asdict
from sqlite3 import IntegrityError

from src.models.records import Animal, MilkRecord, Procedure, identifier
from src.services.report_service import ReportService
from src.storage.animal_repository import AnimalRepository
from src.storage.database import DEFAULT_DATABASE_PATH
from src.storage.milk_repository import MilkRepository
from src.storage.procedure_repository import ProcedureRepository


def require_change(changed):
    if not changed:
        raise ValueError("Запись не найдена")
    return True


class FarmService:
    def __init__(self, database_path=DEFAULT_DATABASE_PATH):
        self.animals = AnimalRepository(database_path)
        self.milk = MilkRepository(database_path)
        self.procedures = ProcedureRepository(database_path)
        self.reports = ReportService(database_path)

    def animal(self, animal_id):
        row = self.animals.get_animal(identifier(animal_id))
        if row is None:
            raise ValueError("Животное не найдено")
        return row

    def list_animals(self, query="", species=""):
        term = query.strip().casefold()
        return [
            row for row in self.animals.list_animals()
            if (not species or row["species"] == species)
            and (term in row["tag_number"].casefold() or term in row["name"].casefold())
        ]

    def save_animal(self, form, record_id=None):
        animal = Animal.from_form(form)
        try:
            if record_id is None:
                return self.animals.add_animal(**asdict(animal))
            identifier(record_id)
            if animal.sex == "male" and self.milk.list_milk_records(record_id):
                raise ValueError("У животного есть надои. Изменить пол нельзя")
            return require_change(self.animals.update_animal(record_id, **asdict(animal)))
        except IntegrityError as error:
            raise ValueError("Бирочный номер уже используется") from error

    def delete_animal(self, record_id):
        try:
            return require_change(self.animals.delete_animal(identifier(record_id)))
        except IntegrityError as error:
            raise ValueError("У животного есть история. Переведите его в архив") from error

    def list_milk(self, animal_id):
        self.animal(animal_id)
        return self.milk.list_milk_records(animal_id)

    def save_milk(self, form, record_id=None):
        record = MilkRecord.from_form(form)
        self.animal(record.animal_id)
        try:
            if record_id is None:
                return self.milk.add_milk_record(**asdict(record))
            return require_change(self.milk.update_milk_record(identifier(record_id), **asdict(record)))
        except IntegrityError as error:
            if "UNIQUE" in str(error):
                raise ValueError("Надой за этот день уже записан") from error
            raise ValueError("Животное не найдено") from error

    def delete_milk(self, record_id):
        return require_change(self.milk.delete_milk_record(identifier(record_id)))

    def list_procedures(self, animal_id):
        self.animal(animal_id)
        return self.procedures.list_procedures(animal_id)

    def save_procedure(self, form, record_id=None):
        record = Procedure.from_form(form)
        self.animal(record.animal_id)
        if record_id is None:
            return self.procedures.add_procedure(**asdict(record))
        return require_change(self.procedures.update_procedure(identifier(record_id), **asdict(record)))

    def delete_procedure(self, record_id):
        return require_change(self.procedures.delete_procedure(identifier(record_id)))

    def summary(self, start="", end="", animal_id=None):
        if animal_id is not None:
            self.animal(animal_id)
        return self.reports.get_summary(start or None, end or None, animal_id)
