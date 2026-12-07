import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "pages"
import "components"

ApplicationWindow {
    id: window
    visible: true
    width: 1200
    height: 750
    minimumWidth: 900
    minimumHeight: 600
    title: "AgroFarm"
    property int currentPage: 0
    color: "white"

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.preferredWidth: 230
            Layout.fillHeight: true
            color: "lightgray"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12

                Text {
                    text: "AgroFarm"
                    font.pixelSize: 26
                    font.bold: true
                    color: "darkgreen"
                    Layout.bottomMargin: 20
                }

                NavigationButton {
                    text: "Животные"
                    active: window.currentPage === 0
                    onClicked: window.currentPage = 0
                }

                NavigationButton {
                    text: "Ветеринария"
                    active: window.currentPage === 1
                    onClicked: window.currentPage = 1
                }

                NavigationButton {
                    text: "Надои молока"
                    active: window.currentPage === 2
                    onClicked: window.currentPage = 2
                }

                NavigationButton {
                    text: "Аналитика"
                    active: window.currentPage === 3
                    onClicked: window.currentPage = 3
                }

                Item {
                    Layout.fillHeight: true
                }

                Text {
                    text: "Система учёта фермы"
                    color: "gray"
                    font.pixelSize: 12
                    Layout.alignment: Qt.AlignHCenter
                }
            }
        }

        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: window.currentPage

            AnimalsPage { objectName: "animalsPage" }
            VeterinaryPage { objectName: "veterinaryPage" }
            MilkPage { objectName: "milkPage" }
            AnalyticsPage { objectName: "analyticsPage" }
        }
    }
}
