import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: page
    color: "white"

    property var animals: []
    property var procedures: []

    function loadAnimals() {
        let result = farm.listAnimals("", "")
        if (result.ok) {
            animals = result.data
            if (animals.length > 0) {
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

    Connections {
        target: farm
        function onDataChanged() {
            page.loadAnimals()
        }
        function onErrorOccurred(message) {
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
        spacing: 20

        Text {
            text: "Ветеринария"
            font.pixelSize: 28
            font.bold: true
            color: "darkgray"
        }

        ComboBox {
            id: animalBox
            Layout.fillWidth: true

            model: page.animals
            textRole: "name"
            valueRole: "id"

            onActivated: page.loadProcedures()
        }

        RowLayout {
            Layout.fillWidth: true

            Text {
                text: "Последние ветеринарные осмотры"
                font.pixelSize: 18
                font.bold: true
                color: "darkgray"
            }

            Item {
                Layout.fillWidth: true
            }

            Button {
                text: "+ Добавить осмотр"
                enabled: page.animals.length > 0
                onClicked: addProcedureDialog.open()
            }
        }

        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true

            clip: true
            spacing: 12

            model: page.procedures

            delegate: Rectangle {
                width: ListView.view.width
                height: 110
                radius: 10
                color: "lightgray"

                Column {
                    anchors.fill: parent
                    anchors.margins: 16
                    spacing: 8

                    Text {
                        text: modelData.title
                        font.pixelSize: 16
                        font.bold: true
                        color: "black"
                    }

                    Text {
                        text: "Дата: " + modelData.procedure_date
                        font.pixelSize: 13
                        color: "gray"
                    }

                    Text {
                        text: "Примечание: " + modelData.notes
                        font.pixelSize: 13
                        color: "gray"
                    }
                }
            }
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

    Dialog {
        id: addProcedureDialog
        title: "Добавление осмотра"
        modal: true
        anchors.centerIn: parent
        width: 400
        standardButtons: Dialog.Save | Dialog.Cancel
        onAccepted: {
            let form = {
                animal_id: animalBox.currentValue,
                procedure_date: procedureDateField.text,
                title: procedureTitleField.text,
                notes: procedureNotesField.text
            }

            let result = farm.addProcedure(form)

            if (result.ok) {
                procedureDateField.text = ""
                procedureTitleField.text = ""
                procedureNotesField.text = ""
            }
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: procedureDateField
                Layout.fillWidth: true
                placeholderText: "Дата (ГГГГ-ММ-ДД)"
            }

            TextField {
                id: procedureTitleField
                Layout.fillWidth: true
                placeholderText: "Название процедуры"
            }

            TextArea {
                id: procedureNotesField
                Layout.fillWidth: true
                placeholderText: "Примечание"
                Layout.preferredHeight: 80
            }
        }
    }
}
