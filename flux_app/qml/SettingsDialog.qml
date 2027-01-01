import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// Design, Farbthema und Sprache; jede Wahl gilt sofort.
Popup {
    id: root

    required property var backend
    property int cornerRadius: 12

    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 320
    padding: 20
    modal: true
    focus: true

    onAboutToShow: backend.refreshDesktopAccent()

    Overlay.modal: Rectangle {
        radius: root.cornerRadius
        color: Theme.overlay
    }
    background: Rectangle {
        radius: Theme.radiusCard
        color: Theme.popover
        border.color: Theme.borderStrong
    }

    component Caption: Text {
        Layout.topMargin: 8
        color: Theme.muted
        font.pixelSize: 11
    }

    contentItem: ColumnLayout {
        spacing: 8

        Text {
            text: qsTr("Einstellungen")
            color: Theme.text
            font.pixelSize: 15
            font.weight: Font.Bold
        }

        Caption { text: qsTr("Design") }
        Flow {
            Layout.fillWidth: true
            spacing: 6

            Repeater {
                model: [
                    { code: "system", label: qsTr("System") },
                    { code: "light", label: qsTr("Hell") },
                    { code: "dark", label: qsTr("Dunkel") }
                ]
                delegate: Chip {
                    required property var modelData
                    text: modelData.label
                    selected: root.backend.appearance === modelData.code
                    onClicked: root.backend.setAppearance(modelData.code)
                }
            }
        }

        Caption { text: qsTr("Farbthema") }
        Flow {
            Layout.fillWidth: true
            spacing: 6

            Repeater {
                model: [
                    { code: "aurora", label: qsTr("Aurora") },
                    { code: "ocean", label: qsTr("Ozean") },
                    { code: "forest", label: qsTr("Wald") },
                    { code: "amber", label: qsTr("Bernstein") },
                    { code: "rose", label: qsTr("Rose") },
                    { code: "desktop", label: qsTr("Desktop") }
                ]
                delegate: Chip {
                    required property var modelData
                    text: modelData.label
                    selected: root.backend.colorTheme === modelData.code
                    // Nur anbieten, wo der Desktop eine Farbe nennt.
                    visible: modelData.code !== "desktop" || root.backend.desktopAccent !== "" || selected
                    dots: Theme.pair(modelData.code, Theme.dark)
                    tint: dots[0]
                    onClicked: root.backend.setColorTheme(modelData.code)
                }
            }
        }

        // Die Namen stehen absichtlich in der jeweiligen Sprache.
        Caption { text: qsTr("Sprache") }
        Flow {
            Layout.fillWidth: true
            spacing: 6

            Repeater {
                model: [{ code: "de", label: "Deutsch" }, { code: "en", label: "English" }]
                delegate: Chip {
                    required property var modelData
                    text: modelData.label
                    selected: root.backend.language === modelData.code
                    onClicked: root.backend.setLanguage(modelData.code)
                }
            }
        }

        TextButton {
            Layout.alignment: Qt.AlignRight
            Layout.topMargin: 10
            text: qsTr("Schließen")
            onClicked: root.close()
        }
    }
}
