import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: page
    color: "white"

    property var summaryData: ({
        active_animals: 0,
        animals_by_species: {},
        total_milk_liters: 0,
        procedure_count: 0
    })

    function loadSummary() {
        let result = farm.summary(startField.text, endField.text)

        if (result.ok) {
            summaryData = result.data
        }
    }

    Connections {
        target: farm

        function onDataChanged() {
            page.loadSummary()
        }

        function onErrorOccurred(message) {
            if (!page.visible)
                return
            errorDialog.text = message
            errorDialog.open()
        }
    }

    Component.onCompleted: {
        loadSummary()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 20

        Text {
            text: "Аналитика"
            font.pixelSize: 28
            font.bold: true
            color: "darkgray"
        }

        Text {
            text: "Статистика сельскохозяйственных животных"
            font.pixelSize: 16
            color: "gray"
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            TextField {
                id: startField
                Layout.fillWidth: true
                placeholderText: "Начало периода (ГГГГ-ММ-ДД)"
            }

            TextField {
                id: endField
                Layout.fillWidth: true
                placeholderText: "Конец периода (ГГГГ-ММ-ДД)"
            }

            Button {
                text: "Применить"
                onClicked: page.loadSummary()
            }
        }

        GridLayout {
            Layout.fillWidth: true
            columns: 2
            columnSpacing: 16
            rowSpacing: 16

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Активные животные"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.active_animals
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Общий надой молока"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.total_milk_liters + " л"
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Ветеринарные процедуры"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.procedure_count
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Коровы"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.animals_by_species["корова"] || 0
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Козы"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.animals_by_species["коза"] || 0
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 125
                radius: 12
                color: "lightgray"

                Column {
                    anchors.centerIn: parent
                    spacing: 10

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "Овцы"
                        font.pixelSize: 15
                        color: "darkslategray"
                    }

                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: page.summaryData.animals_by_species["овца"] || 0
                        font.pixelSize: 28
                        font.bold: true
                        color: "black"
                    }
                }
            }
        }

        Item {
            Layout.fillHeight: true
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
}
