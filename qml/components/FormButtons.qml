import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

RowLayout {
    signal saveRequested()
    signal cancelRequested()

    Item { Layout.fillWidth: true }
    Button {
        text: "Сохранить"
        onClicked: saveRequested()
    }
    Button {
        text: "Отмена"
        onClicked: cancelRequested()
    }
}
