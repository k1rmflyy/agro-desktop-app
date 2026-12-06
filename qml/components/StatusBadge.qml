import QtQuick
Rectangle {
    id: badge
    property string status: "active"
    width: statusText.implicitWidth + 24
    height: 30
    radius: 15
    color: {
        if (status === "active")
            return "lightgreen"
        else if (status === "archived")
            return "lightgray"
        else
            return "gray"
    }
    Text {
        id: statusText
        anchors.centerIn: parent
        text: {
            if (badge.status === "active")
                return "Активно"
            else if (badge.status === "archived")
                return "В архиве"
            else
                return "Неизвестно"
        }
        font.pixelSize: 13
        font.bold: true
        color: {
            if (badge.status === "active")
                return "darkgreen"
            else if (badge.status === "archived")
                return "darkgray"
            else
                return "white"
        }
    }
}
