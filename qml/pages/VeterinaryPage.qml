import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Rectangle {
    id: page
    color: "white"

    property var animals: []
    property var procedures: []
    property var selectedProcedure: null

    function loadAnimals() {
        let result = farm.listAnimals("", "")

        if (result.ok) {
            animals = result.data

            if (animals.length > 0) {
                if (animalBox.currentIndex < 0)
                    animalBox.currentIndex = 0

                loadProcedures()
            } else {
                procedures = []
            }
        }
    }

    function loadProcedures() {
        if (animalBox.currentValue === undefined)
            return

        let result = farm.listProcedures(animalBox.currentValue)

        if (result.ok) {
            procedures = result.data
        }
    }

    function openEditDialog(procedure) {
        selectedProcedure = procedure
        editDateField.text = procedure.procedure_date
        editTitleField.text = procedure.title
        editNotesField.text = procedure.notes
        editProcedureDialog.open()
    }

    Connections {
        target: farm

        function onDataChanged() {
            page.loadAnimals()
        }

        function onErrorOccurred(message) {
            if (!page.visible)
                return
            errorDialog.text = message
            errorDialog.open()
        }
    }

    Component.onCompleted: {
        loadAnimals()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 18

        Text {
            text: "Ветеринария"
            font.pixelSize: 28
            font.bold: true
            color: "darkgray"
        }

        Text {
            text: "Выберите животное:"
            font.pixelSize: 15
            color: "gray"
        }

        ComboBox {
            id: animalBox
            Layout.fillWidth: true
            model: page.animals
            textRole: "name"
            valueRole: "id"

            onActivated: page.loadProcedures()
            onCurrentValueChanged: page.loadProcedures()
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: "Ветеринарные процедуры"
                font.pixelSize: 18
                font.bold: true
                color: "darkgray"
            }

            Item {
                Layout.fillWidth: true
            }

            Button {
                text: "Добавить процедуру"
                enabled: page.animals.length > 0
                onClicked: addProcedureDialog.open()
            }
        }

        Text {
            text: "Всего записей: " + page.procedures.length
            color: "gray"
            font.pixelSize: 13
        }

        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 10
            model: page.procedures

            delegate: Rectangle {
                width: ListView.view.width
                height: 145
                radius: 10
                color: "lightgray"

                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    spacing: 12

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 8

                        Text {
                            text: modelData.title
                            font.pixelSize: 17
                            font.bold: true
                            color: "darkslategray"
                        }

                        Text {
                            text: "Дата: " + modelData.procedure_date
                            font.pixelSize: 14
                            color: "gray"
                        }

                        Text {
                            text: "Примечание: " + modelData.notes
                            font.pixelSize: 13
                            color: "gray"
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }
                    }

                    ColumnLayout {
                        spacing: 8

                        Button {
                            text: "Изменить"
                            onClicked: page.openEditDialog(modelData)
                        }

                        Button {
                            text: "Удалить"
                            onClicked: {
                                page.selectedProcedure = modelData
                                deleteProcedureDialog.open()
                            }
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: addProcedureDialog
        title: "Добавление процедуры"
        modal: true
        anchors.centerIn: parent
        width: 400
        footer: FormButtons {
            onSaveRequested: addProcedureDialog.saveForm()
            onCancelRequested: addProcedureDialog.reject()
        }

        function saveForm() {
            let form = {
                animal_id: animalBox.currentValue,
                procedure_date: addDateField.text,
                title: addTitleField.text,
                notes: addNotesField.text
            }

            let result = farm.addProcedure(form)

            if (result.ok) {
                addProcedureDialog.close()
                addDateField.text = ""
                addTitleField.text = ""
                addNotesField.text = ""
            }
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: addDateField
                Layout.fillWidth: true
                placeholderText: "Дата (ГГГГ-ММ-ДД)"
            }

            TextField {
                id: addTitleField
                Layout.fillWidth: true
                placeholderText: "Название процедуры"
            }

            TextArea {
                id: addNotesField
                Layout.fillWidth: true
                Layout.preferredHeight: 80
                placeholderText: "Примечание"
            }
        }
    }

    Dialog {
        id: editProcedureDialog
        title: "Редактирование процедуры"
        modal: true
        anchors.centerIn: parent
        width: 400
        footer: FormButtons {
            onSaveRequested: editProcedureDialog.saveForm()
            onCancelRequested: editProcedureDialog.reject()
        }

        function saveForm() {
            if (page.selectedProcedure === null)
                return

            let form = {
                animal_id: animalBox.currentValue,
                procedure_date: editDateField.text,
                title: editTitleField.text,
                notes: editNotesField.text
            }

            let result = farm.updateProcedure(
                page.selectedProcedure.id, form
            )

            if (result.ok) {
                editProcedureDialog.close()
                page.selectedProcedure = null
            }
        }

        onRejected: {
            page.selectedProcedure = null
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: editDateField
                Layout.fillWidth: true
                placeholderText: "Дата (ГГГГ-ММ-ДД)"
            }

            TextField {
                id: editTitleField
                Layout.fillWidth: true
                placeholderText: "Название процедуры"
            }

            TextArea {
                id: editNotesField
                Layout.fillWidth: true
                Layout.preferredHeight: 80
                placeholderText: "Примечание"
            }
        }
    }

    Dialog {
        id: deleteProcedureDialog
        title: "Удаление процедуры"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No

        contentItem: Text {
            width: 280
            wrapMode: Text.WordWrap
            text: "Удалить процедуру «"
                  + (page.selectedProcedure
                     ? page.selectedProcedure.title : "")
                  + "»?"
        }

        onAccepted: {
            if (page.selectedProcedure !== null) {
                farm.deleteProcedure(page.selectedProcedure.id)
                page.selectedProcedure = null
            }
        }

        onRejected: {
            page.selectedProcedure = null
        }
    }

    Dialog {
        id: errorDialog
        title: "Ошибка"
        modal: true
        anchors.centerIn: parent
        property alias text: errorText.text

        contentItem: Text {
            id: errorText
            width: 280
            wrapMode: Text.WordWrap
        }

        standardButtons: Dialog.Ok
    }
}
