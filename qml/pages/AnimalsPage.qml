import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Rectangle {
    id: page
    color: "white"
    property var animals: []
    function loadAnimals() {
        let result = farm.listAnimals(searchField.text, speciesBox.currentValue)
        if (result.ok) {
            animals = result.data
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
            text: "Животные"
            font.pixelSize: 28
            font.bold: true
            color: "darkgray"
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            TextField {
                id: searchField
                Layout.fillWidth: true
                placeholderText: "Поиск по кличке или номеру"

                onTextChanged: page.loadAnimals()
            }

            ComboBox {
                id: speciesBox
                Layout.preferredWidth: 150

                model: [
                    {text: "Все виды", value: ""},
                    {text: "Коровы", value: "корова"},
                    {text: "Козы", value: "коза"},
                    {text: "Овцы", value: "овца"}
                ]

                textRole: "text"
                valueRole: "value"

                onActivated: page.loadAnimals()
            }
        }

        Button {
            text: "Добавить животное"
            onClicked: addAnimalDialog.open()
        }

        ListView {
            id: animalList
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 12
            model: page.animals

            delegate: AnimalCard {
                width: animalList.width
                animalName: modelData.name
                animalNumber: modelData.tag_number
                species: modelData.species
                sex: modelData.sex
                birthDate: modelData.birth_date
                status: modelData.status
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
        id: addAnimalDialog
        title: "Добавление животного"
        modal: true
        anchors.centerIn: parent
        width: 400
        standardButtons: Dialog.Save | Dialog.Cancel

        onAccepted: {
            let form = {
                tag_number: tagField.text,
                name: nameField.text,
                species: speciesField.currentValue,
                sex: sexField.currentValue,
                birth_date: dateField.text,
                status: "active"
            }

            let result = farm.addAnimal(form)

            if (result.ok) {
                tagField.text = ""
                nameField.text = ""
                dateField.text = ""
            }
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: tagField
                Layout.fillWidth: true
                placeholderText: "Бирочный номер"
            }

            TextField {
                id: nameField
                Layout.fillWidth: true
                placeholderText: "Кличка"
            }

            ComboBox {
                id: speciesField
                Layout.fillWidth: true
                model: [
                    {text: "Корова", value: "корова"},
                    {text: "Коза", value: "коза"},
                    {text: "Овца", value: "овца"}
                ]
                textRole: "text"
                valueRole: "value"
            }

            ComboBox {
                id: sexField
                Layout.fillWidth: true
                model: [
                    {text: "Самка", value: "female"},
                    {text: "Самец", value: "male"}
                ]
                textRole: "text"
                valueRole: "value"
            }

            TextField {
                id: dateField
                Layout.fillWidth: true
                placeholderText: "Дата рождения (ГГГГ-ММ-ДД)"
            }
        }
    }
}
