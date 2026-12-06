import QtQuick

Rectangle {
    id: card
    property string animalName: "Без клички"
    property string animalNumber: "Не указан"
    property string species: "Не указан"
    property string sex: "Не указан"
    property string birthDate: "Не указана"
    property string status: "active"
    width: 340
    height: 190
    radius: 12
    color: "white"
    border.color: "lightgray"
    border.width: 1
    Column {
        anchors.fill: parent
        anchors.margins: 15
        spacing: 10
        Row {
            width: parent.width
            spacing: 10

            Text {
                width: parent.width - 110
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
            width: parent.width
            height: 1
            color: "gray"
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
    }
}