import QtQuick
import QtQuick.Controls

Button {
    id: control
    property bool active: false
    width: parent ? parent.width : 200
    height: 50
    background: Rectangle {
        radius: 10
        color: control.active ? "darkgreen" :
               control.hovered ? "lightgreen" : "transparent"}
    contentItem: Text {
        text: control.text
        color: control.active ? "white" : "gray"
        font.pixelSize: 15
        font.bold: control.active
        verticalAlignment: Text.AlignVCenter
        leftPadding: 16}
}
