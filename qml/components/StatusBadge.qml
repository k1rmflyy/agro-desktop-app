import QtQuick

Rectangle {
    id: badge
    property string status: "Неизвестно"
    width: statusText.implicitWidth + 24
    height: 30
    radius: 15
    color: {
        if (status === "Здоров")
            return "lightgreen"
        else if (status === "Наблюдение")
            return "gold"
        else if (status === "Болен")
            return "lightcoral"
        else
            return "gray"}

    Text {
        id: statusText
        anchors.centerIn: parent
        text: badge.status
        font.pixelSize: 13
        font.bold: true
        color: {
            if (badge.status === "Здоров")
                return "darkgreen"
            else if (badge.status === "Наблюдение")
                return "darkgoldenrod"
            else if (badge.status === "Болен")
                return "darkred"
            else
                return "#374151"}
    }
}