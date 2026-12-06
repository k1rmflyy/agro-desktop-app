"""Поля форм. Идентификатор самой записи выдаёт SQLite после сохранения."""
from dataclasses import dataclass
from math import isfinite

from src.storage.connection import validate_date


def identifier(value):
    if type(value) is not int or not 0 < value < 2**63:
        raise ValueError("Выберите существующую запись")
    return value


def text(value, label, required=True):
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"Проверьте поле «{label}»")
    return value.strip()


def choice(value, options):
    if value not in options:
        raise ValueError("Допустимые значения: " + ", ".join(options))
    return value


@dataclass(frozen=True)
class Animal:
    tag_number: str
    name: str
    species: str
    sex: str
    birth_date: str
    status: str

    @classmethod
    def from_form(cls, form):
        validate_date(form.get("birth_date"))
        return cls(
            text(form.get("tag_number"), "Бирочный номер"),
            text(form.get("name", ""), "Кличка", required=False),
            choice(form.get("species"), ("корова", "коза", "овца")),
            choice(form.get("sex"), ("female", "male")),
            form["birth_date"],
            choice(form.get("status", "active"), ("active", "archived")),
        )


@dataclass(frozen=True)
class MilkRecord:
    animal_id: int
    record_date: str
    liters: float

    @classmethod
    def from_form(cls, form):
        validate_date(form.get("record_date"))
        raw = form.get("liters")
        try:
            liters = float(raw.replace(",", ".") if isinstance(raw, str) else raw)
        except (ValueError, TypeError, OverflowError):
            raise ValueError("Введите надой в литрах") from None
        if isinstance(raw, bool) or not isfinite(liters) or liters <= 0:
            raise ValueError("Надой должен быть положительным конечным числом")
        return cls(identifier(form.get("animal_id")), form["record_date"], liters)


@dataclass(frozen=True)
class Procedure:
    animal_id: int
    procedure_date: str
    title: str
    notes: str

    @classmethod
    def from_form(cls, form):
        validate_date(form.get("procedure_date"))
        return cls(
            identifier(form.get("animal_id")), form["procedure_date"],
            text(form.get("title"), "Название процедуры"),
            text(form.get("notes", ""), "Примечание", required=False),
        )
