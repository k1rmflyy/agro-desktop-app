from sqlite3 import Error as DatabaseError

from PySide6.QtCore import QObject, Signal, Slot


class FarmController(QObject):
    dataChanged = Signal()
    errorOccurred = Signal(str)

    def __init__(self, service, parent=None):
        super().__init__(parent)
        self.service = service

    def _call(self, action, *args, changed=False):
        try:
            value = action(*args)
        except ValueError as error:
            message = str(error)
        except (DatabaseError, OSError):
            message = "Не удалось выполнить операцию с базой данных"
        else:
            if changed:
                self.dataChanged.emit()
            return {"ok": True, "data": value}
        self.errorOccurred.emit(message)
        return {"ok": False, "error": message}

    @Slot(str, str, result="QVariantMap")
    def listAnimals(self, query, species):
        return self._call(self.service.list_animals, query, species)

    @Slot(int, result="QVariantMap")
    def listMilk(self, animal_id):
        return self._call(self.service.list_milk, animal_id)

    @Slot(int, result="QVariantMap")
    def listProcedures(self, animal_id):
        return self._call(self.service.list_procedures, animal_id)

    @Slot(str, str, result="QVariantMap")
    @Slot(str, str, int, result="QVariantMap")
    def summary(self, start, end, animal_id=None):
        return self._call(self.service.summary, start, end, animal_id)

    @Slot("QVariantMap", result="QVariantMap")
    def addAnimal(self, form):
        return self._call(self.service.save_animal, form, changed=True)

    @Slot(int, "QVariantMap", result="QVariantMap")
    def updateAnimal(self, record_id, form):
        return self._call(self.service.save_animal, form, record_id, changed=True)

    @Slot(int, result="QVariantMap")
    def deleteAnimal(self, record_id):
        return self._call(self.service.delete_animal, record_id, changed=True)

    @Slot("QVariantMap", result="QVariantMap")
    def addMilk(self, form):
        return self._call(self.service.save_milk, form, changed=True)

    @Slot(int, "QVariantMap", result="QVariantMap")
    def updateMilk(self, record_id, form):
        return self._call(self.service.save_milk, form, record_id, changed=True)

    @Slot(int, result="QVariantMap")
    def deleteMilk(self, record_id):
        return self._call(self.service.delete_milk, record_id, changed=True)

    @Slot("QVariantMap", result="QVariantMap")
    def addProcedure(self, form):
        return self._call(self.service.save_procedure, form, changed=True)

    @Slot(int, "QVariantMap", result="QVariantMap")
    def updateProcedure(self, record_id, form):
        return self._call(self.service.save_procedure, form, record_id, changed=True)

    @Slot(int, result="QVariantMap")
    def deleteProcedure(self, record_id):
        return self._call(self.service.delete_procedure, record_id, changed=True)
