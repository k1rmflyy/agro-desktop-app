
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: card

    property string animalName: "Без клички"
    property string animalNumber: "Не указан"
    property string species: "Не указан"
    property string sex: "Не указан"
    property string birthDate: "Не указана"
    property string status: "active"

    signal editRequested()
    signal deleteRequested()

    width: 340
    height: 230
    radius: 12
    color: "white"
    border.color: "lightgray"
    border.width: 1

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 15
        spacing: 10

        RowLayout {
            Layout.fillWidth: true
            spacing: 10

            Text {
                Layout.fillWidth: true
                text: card.animalName
                font.pixelSize: 18
                font.bold: true
                color: "gray"
                elide: Text.ElideRight
            }

            StatusBadge {
                status: card.status
            }
        }

        Text {
            text: "Бирочный номер: " + card.animalNumber
            font.pixelSize: 12
            color: "gray"
        }

        Rectangle {
            Layout.fillWidth: true
            height: 1
            color: "lightgray"
        }

        Text {
            text: "Вид: " + card.species
            font.pixelSize: 14
            color: "gray"
        }

        Text {
            text: "Пол: " + (card.sex === "female" ? "Самка" : "Самец")
            font.pixelSize: 14
            color: "gray"
        }

        Text {
            text: "Дата рождения: " + card.birthDate
            font.pixelSize: 14
            color: "gray"
        }

        Item {
            Layout.fillHeight: true
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 10

            Button {
                Layout.fillWidth: true
                text: "Изменить"
                onClicked: card.editRequested()
            }

            Button {
                Layout.fillWidth: true
                text: "Удалить"
                onClicked: card.deleteRequested()
            }
        }
    }
}
