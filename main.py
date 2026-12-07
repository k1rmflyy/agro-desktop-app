"""Запуск приложения: python main.py."""
import argparse
import sqlite3
import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from src.controllers.farm_controller import FarmController
from src.services.farm_service import FarmService
from src.storage.database import DEFAULT_DATABASE_PATH, initialize_database


def create_engine(database_path=DEFAULT_DATABASE_PATH):
    """Связать существующие хранилища, контроллер и QML-страницы."""
    initialize_database(database_path)
    QQuickStyle.setStyle('Basic')
    engine = QQmlApplicationEngine()
    controller = FarmController(FarmService(database_path), engine)
    engine.rootContext().setContextProperty('farm', controller)
    engine.load(Path(__file__).resolve().parent / 'qml' / 'Main.qml')
    if not engine.rootObjects():
        raise RuntimeError('Не удалось загрузить qml/Main.qml. Подробности выше.')
    return engine, controller


def main():
    parser = argparse.ArgumentParser(description='Учёт сельскохозяйственных животных')
    parser.add_argument('--database', type=Path, default=DEFAULT_DATABASE_PATH,
                        help='Путь к SQLite-базе (по умолчанию data/farm.db)')
    args = parser.parse_args()
    app = QGuiApplication(sys.argv[:1])
    app.setApplicationName('AgroFarm')
    try:
        engine, controller = create_engine(args.database)
    except (sqlite3.Error, OSError, RuntimeError) as error:
        print(f'Не удалось запустить приложение: {error}', file=sys.stderr)
        return 1
    # Ссылки на engine и controller живут до завершения цикла событий.
    return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
