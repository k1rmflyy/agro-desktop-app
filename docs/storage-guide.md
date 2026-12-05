# Часть проекта: хранение данных и аналитика

## Что сделано

SQLite хранит животных, суточные надои и ветеринарные процедуры. Есть добавление,
просмотр, изменение и удаление записей, история конкретного животного и отчёт.
Все операции сохраняются сразу. Данные переживают закрытие программы.

## Запуск на Windows

Команды выполняются из корня репозитория:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe demo.py
```

Для этой части внешние библиотеки не нужны: SQLite и unittest входят в Python.
PySide6 понадобится при подключении общего QML-интерфейса.

`demo.py` создаёт отдельную `data/demo.db`, добавляет 10 животных, 3 записи
надоя и 2 процедуры. Повторный запуск читает существующие данные и ничего
не добавляет. Если база уже содержит хотя бы одно животное, заполнение пропускается.
Ожидаемые показатели на новой демонстрационной базе: 10 животных, 41.5 л, 2 процедуры.
Даты учебных записей: 1–2 декабря 2026 года. Общий отчёт показывает весь период.
Рабочая `data/farm.db` при демонстрации не изменяется.

Создание пустой рабочей базы:

```powershell
.\.venv\Scripts\python.exe -m src.storage.database
```

## Подключение для Егора

Все классы принимают путь к базе; по умолчанию используется `data/farm.db`.
При старте сначала вызвать `initialize_database()`, затем создавать хранилища.

```python
from src.storage.database import initialize_database
from src.storage.animal_repository import AnimalRepository
from src.storage.milk_repository import MilkRepository
from src.storage.procedure_repository import ProcedureRepository
from src.services.report_service import ReportService

initialize_database()
animals = AnimalRepository()
milk = MilkRepository()
procedures = ProcedureRepository()
reports = ReportService()
```

| Класс | Методы |
|---|---|
| AnimalRepository | add_animal, list_animals, get_animal, update_animal, delete_animal |
| MilkRepository | add_milk_record, list_milk_records, update_milk_record, delete_milk_record |
| ProcedureRepository | add_procedure, list_procedures, update_procedure, delete_procedure |
| ReportService | get_summary |

Точные вызовы новых методов:

```python
# animal_id берётся из выбранного животного, а не задаётся константой.
record_id = milk.add_milk_record(
    animal_id=animal_id, record_date="2026-12-03", liters=18.5)
milk.list_milk_records()           # Все надои
milk.list_milk_records(animal_id)  # История выбранного животного
milk.update_milk_record(record_id, animal_id=animal_id,
                        record_date="2026-12-03", liters=19)
milk.delete_milk_record(record_id)

procedure_id = procedures.add_procedure(animal_id=animal_id,
    procedure_date="2026-12-03", title="Осмотр", notes="Плановый")
procedures.list_procedures(animal_id)  # Без аргумента — все записи
procedures.update_procedure(procedure_id, animal_id=animal_id,
    procedure_date="2026-12-03", title="Повторный осмотр", notes="Без замечаний")
procedures.delete_procedure(procedure_id)

reports.get_summary()  # Весь период
reports.get_summary("2026-12-01", "2026-12-31")
reports.get_summary("2026-12-01", "2026-12-31", animal_id)
```

Добавление возвращает ID. Списки возвращают `list[dict]`, пустой результат — `[]`.
Изменение и удаление возвращают `True`, при отсутствующем ID — `False`.
`get_animal` возвращает словарь или `None`.
При изменении передаются все поля записи, это не частичное обновление.

Отчёт возвращает `active_animals` (количество животных на учёте),
`animals_by_species` (численность по видам), `total_milk_liters` и `procedure_count`.
Границы периода включены. Необязательный `animal_id` ограничивает только надои
и процедуры; численность всегда относится ко всему текущему поголовью.
История архивных животных включается в расчёт.

## Ошибки и ограничения

- `ValueError`: неверная дата, неположительный/бесконечный надой, надой самца,
  пустое название процедуры или неправильный период отчёта.
- `sqlite3.IntegrityError`: повтор бирочного номера, повтор надоя за день,
  отсутствующее связанное животное, удаление животного с историей.
- Другие `sqlite3.Error` и `OSError`: повреждённая/недоступная база или файл.

Контроллер Егора должен перехватывать эти исключения и передавать понятное
сообщение интерфейсу Лёши. Демонстрационный запуск уже выводит сообщение
в консоль и возвращает код 1 при ошибке. Повреждённую базу не удаляет и не заменяет.

Для животных сохраняются исходные методы: проверки формата даты рождения,
поиск, фильтры и пользовательские сообщения остаются в бизнес-логике Егора.
Если у самки есть история надоев, при изменении пола Егор должен учитывать
это правило в сервисе. SQLite ограничивает допустимые значения полей,
уникальность бирок, связи и положительные надои.

## Что показать преподавателю

1. Запустить тесты: 17 проверок, результат OK.
2. Запустить `demo.py`: список животных, история первого животного и показатели.
3. Запустить повторно: те же записи и показатели, без дублирования.
4. Показать таблицы в database.py, методы хранилищ и свои коммиты.

Текст для объяснения:

> Моя часть — хранение данных и аналитика. Я использовал SQLite и связал
> записи надоев и процедур с животными по ID. Реализовал операции создания,
> чтения, изменения и удаления. Удаление животного с историей блокируется.
> Показатели считаются по текущим данным, есть выбор периода и животного.
> Свою часть я проверил отдельно от интерфейса: данные сохраняются после
> повторного запуска, демонстрационные записи не дублируются.

## Что остаётся у команды

Егор: бизнес-логика, поиск, фильтры, QObject/Slot/Signal-контроллеры.
Лёша: QML-страницы, формы, навигация и отображение ошибок.
Общее подключение к QML, проверка на другом компьютере, review PR
и учебный конфликт Git выполняются командой. Этот модуль завершает часть
хранения и аналитики, но не является готовым графическим приложением.
