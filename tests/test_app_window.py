"""Полное окно проверяется в отдельном процессе с QGuiApplication."""
import os
import subprocess
import sys
import unittest
from pathlib import Path
from importlib.util import find_spec


@unittest.skipUnless(find_spec('PySide6'), 'Для проверки окна нужен PySide6')
class AppWindowTests(unittest.TestCase):
    def test_window_data_refresh_navigation_and_error(self):
        script = r'''
import tempfile
from pathlib import Path
from PySide6.QtCore import QObject
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlExpression
from main import create_engine

app = QGuiApplication([])
with tempfile.TemporaryDirectory() as directory:
    engine, farm = create_engine(Path(directory) / 'farm.db')
    root = engine.rootObjects()[0]
    def events():
        for _ in range(10):
            app.processEvents()
    def value(obj, name):
        result = obj.property(name)
        return result.toVariant() if hasattr(result, 'toVariant') else result
    def qml(page, source):
        expression = QQmlExpression(QQmlEngine.contextForObject(page.children()[0]), page, source)
        expression.evaluate()
        assert not expression.hasError(), expression.error().toString()
    events()
    pages = [root.findChild(QObject, name) for name in
             ('animalsPage', 'veterinaryPage', 'milkPage', 'analyticsPage')]
    assert all(pages), 'Не все страницы найдены'
    for index, page in enumerate(pages):
        root.setProperty('currentPage', index)
        events()
        assert page.property('visible'), 'Навигация не переключает страницу'
    root.setProperty('currentPage', 0)
    form = dict(tag_number='TEST-1', name='Марта', species='корова',
                sex='female', birth_date='2022-01-01', status='active')
    added = farm.addAnimal(form)
    assert added['ok'], added
    events()
    assert len(value(pages[0], 'animals')) == 1
    animal_id = added['data']
    root.setProperty('currentPage', 2)
    events()
    qml(pages[2], 'addMilkDialog.open(); addDateField.text = "2026-12-07"; '
                 'addLitersField.text = "12,5"; addMilkDialog.footer.saveRequested()')
    root.setProperty('currentPage', 1)
    events()
    qml(pages[1], 'addProcedureDialog.open(); addDateField.text = "2026-12-07"; '
                 'addTitleField.text = "Осмотр"; addProcedureDialog.footer.saveRequested()')
    events()
    assert len(value(pages[2], 'milkRecords')) == 1
    assert len(value(pages[1], 'procedures')) == 1
    summary = value(pages[3], 'summaryData')
    assert summary['total_milk_liters'] == 12.5 and summary['procedure_count'] == 1, summary
    root.setProperty('currentPage', 0)
    events()
    assert not farm.addAnimal(form)['ok']
    events()
    errors = [obj for obj in root.findChildren(QObject)
              if obj.inherits('QQuickPopup') and obj.property('title') == 'Ошибка'
              and obj.property('visible')]
    assert len(errors) == 1, f'Одновременно открыто окон ошибок: {len(errors)}'
    for dialog in errors:
        dialog.close()
    qml(pages[0], 'addAnimalDialog.open(); tagField.text = "TEST-1"; '
                 'dateField.text = "2022-01-01"; addAnimalDialog.footer.saveRequested()')
    events()
    dialogs = [obj for obj in root.findChildren(QObject) if obj.inherits('QQuickPopup')]
    invalid_form = next(obj for obj in dialogs if obj.property('title') == 'Добавление животного')
    assert invalid_form.property('visible'), 'Форма закрылась при ошибке сохранения'
    for dialog in dialogs:
        dialog.close()
    qml(pages[0], 'page.openEditDialog(page.animals[0]); '
                 'editStatusField.currentIndex = 1; editAnimalDialog.footer.saveRequested()')
    events()
    assert farm.service.animal(animal_id)['status'] == 'archived'
    assert len(farm.service.list_milk(animal_id)) == 1
    assert len(farm.service.list_procedures(animal_id)) == 1
    root.close()
    engine.deleteLater()
    events()
'''
        env = dict(os.environ, QT_QPA_PLATFORM='offscreen', QT_QUICK_BACKEND='software')
        result = subprocess.run([sys.executable, '-X', 'utf8', '-c', script],
                                cwd=Path(__file__).resolve().parents[1], env=env,
                                capture_output=True, text=True, encoding='utf-8', timeout=45)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
