import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    visible: true
    width: 1200
    height: 750
    title: "AgroFarm"

    Rectangle {
        anchors.fill: parent
        color: "#f4f6f8"

        Text {
            anchors.centerIn: parent
            text: "AgroFarm"
            font.pixelSize: 32
            font.bold: true
            color: "#263238"
        }
    }
}