import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Rectangle {
    id: page
    color: "white"

    property var animals: []
    property var selectedAnimal: null

    function loadAnimals() {
        let result = farm.listAnimals(searchField.text, speciesBox.currentValue)

        if (result.ok) {
            animals = result.data
        }
    }

    function openEditDialog(animal) {
        selectedAnimal = animal

        editTagField.text = animal.tag_number
        editNameField.text = animal.name || ""
        editSpeciesField.currentIndex =
                editSpeciesField.model.findIndex(item => item.value === animal.species)
        editSexField.currentIndex =
                editSexField.model.findIndex(item => item.value === animal.sex)
        editDateField.text = animal.birth_date
        editStatusField.currentIndex = animal.status === "archived" ? 1 : 0

        editAnimalDialog.open()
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

                onEditRequested: page.openEditDialog(modelData)

                onDeleteRequested: {
                    page.selectedAnimal = modelData
                    deleteAnimalDialog.open()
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
        id: addAnimalDialog
        title: "Добавление животного"
        modal: true
        anchors.centerIn: parent
        width: 400
        footer: FormButtons {
            onSaveRequested: addAnimalDialog.saveForm()
            onCancelRequested: addAnimalDialog.reject()
        }

        function saveForm() {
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
                addAnimalDialog.close()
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

    Dialog {
        id: editAnimalDialog
        title: "Редактирование животного"
        modal: true
        anchors.centerIn: parent
        width: 400
        footer: FormButtons {
            onSaveRequested: editAnimalDialog.saveForm()
            onCancelRequested: editAnimalDialog.reject()
        }

        function saveForm() {
            if (page.selectedAnimal === null)
                return

            let form = {
                tag_number: editTagField.text,
                name: editNameField.text,
                species: editSpeciesField.currentValue,
                sex: editSexField.currentValue,
                birth_date: editDateField.text,
                status: editStatusField.currentValue
            }

            let result = farm.updateAnimal(page.selectedAnimal.id, form)

            if (result.ok) {
                editAnimalDialog.close()
                page.selectedAnimal = null
            }
        }

        contentItem: ColumnLayout {
            spacing: 10

            TextField {
                id: editTagField
                Layout.fillWidth: true
                placeholderText: "Бирочный номер"
            }

            TextField {
                id: editNameField
                Layout.fillWidth: true
                placeholderText: "Кличка"
            }

            ComboBox {
                id: editSpeciesField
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
                id: editSexField
                Layout.fillWidth: true
                model: [
                    {text: "Самка", value: "female"},
                    {text: "Самец", value: "male"}
                ]
                textRole: "text"
                valueRole: "value"
            }

            TextField {
                id: editDateField
                Layout.fillWidth: true
                placeholderText: "Дата рождения (ГГГГ-ММ-ДД)"
            }

            ComboBox {
                id: editStatusField
                Layout.fillWidth: true
                model: [
                    {text: "На учёте", value: "active"},
                    {text: "В архиве", value: "archived"}
                ]
                textRole: "text"
                valueRole: "value"
            }
        }
    }

    Dialog {
        id: deleteAnimalDialog
        title: "Удаление животного"
        modal: true
        anchors.centerIn: parent

        standardButtons: Dialog.Yes | Dialog.No

        contentItem: Text {
            width: 280
            wrapMode: Text.WordWrap
            text: "Вы действительно хотите удалить животное «"
                  + (page.selectedAnimal ? page.selectedAnimal.name : "")
                  + "»?"
        }

        onAccepted: {
            if (page.selectedAnimal !== null) {
                farm.deleteAnimal(page.selectedAnimal.id)
                page.selectedAnimal = null
            }
        }

        onRejected: {
            page.selectedAnimal = null
        }
    }
}
