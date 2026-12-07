import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Rectangle {
    id: page
    color: "white"

    property var animals: []
    property var milkRecords: []
    property var selectedRecord: null

    function loadAnimals() {
        let result = farm.listAnimals("", "")

        if (result.ok) {
            animals = result.data.filter(animal => animal.sex === "female")

            if (animals.length > 0) {
                if (animalBox.currentIndex < 0)
                    animalBox.currentIndex = 0

                loadMilk()
            } else {
                milkRecords = []
            }
        }
    }

    function loadMilk() {
        if (animalBox.currentValue === undefined)
            return

        let result = farm.listMilk(animalBox.currentValue)

        if (result.ok) {
            milkRecords = result.data
        }
    }

    function openEditDialog(record) {
        selectedRecord = record
        editDateField.text = record.record_date
        editLitersField.text = String(record.liters)
        editMilkDialog.open()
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
            text: "Учёт надоев молока"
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

            onActivated: page.loadMilk()
            onCurrentValueChanged: page.loadMilk()
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: "Записи о надоях"
                font.pixelSize: 18
                font.bold: true
                color: "darkgray"
            }

            Item {
                Layout.fillWidth: true
            }

            Button {
                text: "Добавить надой"
                enabled: page.animals.length > 0
                onClicked: addMilkDialog.open()
            }
        }

        Text {
            text: "Всего записей: " + page.milkRecords.length
            color: "gray"
            font.pixelSize: 13
        }

        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 10
            model: page.milkRecords

            delegate: Rectangle {
                width: ListView.view.width
                height: 105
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
                            text: modelData.record_date
                            font.pixelSize: 16
                            font.bold: true
                            color: "darkslategray"
                        }

                        Text {
                            text: String(modelData.liters) + " л"
                            font.pixelSize: 20
                            font.bold: true
                            color: "darkgreen"
                        }
                    }

                    Button {
                        text: "Изменить"
                        onClicked: page.openEditDialog(modelData)
                    }

                    Button {
                        text: "Удалить"
                        onClicked: {
                            page.selectedRecord = modelData
                            deleteMilkDialog.open()
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: addMilkDialog
        title: "Добавление надоя"
        modal: true
        anchors.centerIn: parent
        width: 380
        footer: FormButtons {
            onSaveRequested: addMilkDialog.saveForm()
            onCancelRequested: addMilkDialog.reject()
        }

        function saveForm() {
            let form = {
                animal_id: animalBox.currentValue,
                record_date: addDateField.text,
                liters: addLitersField.text
            }

            let result = farm.addMilk(form)

            if (result.ok) {
                addMilkDialog.close()
                addDateField.text = ""
                addLitersField.text = ""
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
                id: addLitersField
                Layout.fillWidth: true
                placeholderText: "Количество литров"
                inputMethodHints: Qt.ImhFormattedNumbersOnly
            }
        }
    }

    Dialog {
        id: editMilkDialog
        title: "Редактирование надоя"
        modal: true
        anchors.centerIn: parent
        width: 380
        footer: FormButtons {
            onSaveRequested: editMilkDialog.saveForm()
            onCancelRequested: editMilkDialog.reject()
        }

        function saveForm() {
            if (page.selectedRecord === null)
                return

            let form = {
                animal_id: animalBox.currentValue,
                record_date: editDateField.text,
                liters: editLitersField.text
            }

            let result = farm.updateMilk(page.selectedRecord.id, form)

            if (result.ok) {
                editMilkDialog.close()
                page.selectedRecord = null
            }
        }

        onRejected: {
            page.selectedRecord = null
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: editDateField
                Layout.fillWidth: true
                placeholderText: "Дата (ГГГГ-ММ-ДД)"
            }

            TextField {
                id: editLitersField
                Layout.fillWidth: true
                placeholderText: "Количество литров"
                inputMethodHints: Qt.ImhFormattedNumbersOnly
            }
        }
    }

    Dialog {
        id: deleteMilkDialog
        title: "Удаление надоя"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No

        contentItem: Text {
            width: 280
            wrapMode: Text.WordWrap
            text: "Удалить запись о надое от "
                  + (page.selectedRecord
                     ? page.selectedRecord.record_date : "")
                  + "?"
        }

        onAccepted: {
            if (page.selectedRecord !== null) {
                farm.deleteMilk(page.selectedRecord.id)
                page.selectedRecord = null
            }
        }

        onRejected: {
            page.selectedRecord = null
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
