import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from src.services.farm_service import FarmService
from src.storage.database import initialize_database


@unittest.skipUnless(find_spec("PySide6"), "Для проверки QML нужен PySide6")
class ControllerTests(unittest.TestCase):
    def test_qml_calls_and_signals(self):
        from PySide6.QtCore import QCoreApplication, QUrl
        from PySide6.QtQml import QQmlComponent, QQmlEngine
        from src.controllers.farm_controller import FarmController

        app = QCoreApplication.instance() or QCoreApplication([])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "farm.db"
            initialize_database(path)
            controller = FarmController(FarmService(path))
            changes, errors = [], []
            controller.dataChanged.connect(lambda: changes.append(True))
            controller.errorOccurred.connect(errors.append)
            engine = QQmlEngine()
            engine.rootContext().setContextProperty("farm", controller)
            component = QQmlComponent(engine)
            component.setData(b"""
                import QtQml
                QtObject {
                    property bool passed: false
                    Component.onCompleted: {
                        let form = {tag_number:"A", species:"\\u043a\\u043e\\u0437\\u0430",
                                    birth_date:"2022-01-01", sex:"female"}
                        let added = farm.addAnimal(form)
                        let duplicate = farm.addAnimal(form)
                        let rows = farm.listAnimals("", "")
                        passed = added.ok && !duplicate.ok && rows.ok
                              && rows.data.length === 1 && rows.data[0].id === added.data
                    }
                }
            """, QUrl())
            root = component.create()
            self.assertIsNotNone(root, component.errorString())
            self.assertTrue(root.property("passed"))
            self.assertEqual(changes, [True])
            self.assertEqual(len(errors), 1)
