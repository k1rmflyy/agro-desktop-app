import QtQuick

Rectangle {
    id: card
    property string animalName: "Без клички"
    property string animalNumber: "Не указан"
    property string breed: "Не указана"
    property string animalWeight: "Не указан"
    property string status: "Неизвестно"
    width: 340
    height: 170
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
            text: "Уникальный номер: " + card.animalNumber
            font.pixelSize: 12
            color: "gray"
        }
        Rectangle {
            width: parent.width
            height: 1
            color: "gray"
        }
        Text {
            text: "Порода: " + card.breed
            font.pixelSize: 14
            color: "gray"
        }
        Text {
            text: "Вес: " + card.animalWeight
            font.pixelSize: 14
            color: "gray"
        }
    }
}
