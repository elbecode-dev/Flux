import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Popup {
    id: root

    required property var backend
    property int cornerRadius: 12

    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 300
    padding: 24
    modal: true
    focus: true

    Overlay.modal: Rectangle {
        radius: root.cornerRadius
        color: "#b0050812"
    }

    background: Rectangle {
        radius: Theme.radiusCard
        color: Theme.popover
        border.color: Theme.borderStrong
    }

    component Link: AbstractButton {
        id: link
        required property url target

        Layout.alignment: Qt.AlignHCenter
        hoverEnabled: true
        onClicked: Qt.openUrlExternally(target)
        Accessible.role: Accessible.Link
        Accessible.name: text

        HoverHandler { cursorShape: Qt.PointingHandCursor }

        contentItem: Text {
            text: link.text
            color: Theme.down
            font.pixelSize: 13
            font.underline: link.hovered || link.visualFocus
        }
    }

    contentItem: ColumnLayout {
        spacing: 8

        Image {
            Layout.alignment: Qt.AlignHCenter
            source: "../icon.svg"
            sourceSize: Qt.size(64, 64)
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "Flux"
            color: Theme.text
            font.pixelSize: 20
            font.weight: Font.Bold
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: qsTr("Version %1").arg(Qt.application.version)
            color: Theme.muted
            font.pixelSize: 11
        }
        Text {
            Layout.fillWidth: true
            Layout.topMargin: 4
            Layout.bottomMargin: 4
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            text: qsTr("Download, Upload, Ping und Bufferbloat messen.")
            color: Theme.text
            font.pixelSize: 12
        }
        Link {
            text: "www.elbecode.dev"
            target: "https://www.elbecode.dev"
        }
        Link {
            text: "hallo@elbecode.dev"
            target: "mailto:hallo@elbecode.dev"
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 4
            text: qsTr("elbecode · GPL-3.0")
            color: Theme.muted
            font.pixelSize: 11
        }
        // Sprachwahl; die Namen stehen absichtlich in der jeweiligen Sprache.
        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 6
            spacing: 6
            Accessible.name: qsTr("Sprache")

            Repeater {
                model: [{ code: "de", label: "Deutsch" }, { code: "en", label: "English" }]
                delegate: TextButton {
                    id: choice
                    required property var modelData
                    readonly property bool current: root.backend.language === modelData.code
                    text: modelData.label
                    tone: current ? Theme.text : Theme.muted
                    edge: current ? Theme.primary : Theme.borderStrong
                    Accessible.checked: current
                    onClicked: root.backend.setLanguage(modelData.code)
                }
            }
        }
        Button {
            id: done
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 8
            Layout.preferredWidth: 110
            Layout.preferredHeight: 30
            text: qsTr("Schließen")
            font.pixelSize: 12
            onClicked: root.close()
            background: Rectangle {
                radius: Theme.radius
                color: done.hovered ? Theme.controlHover : Theme.control
                border.color: done.visualFocus ? Theme.primary : Theme.borderStrong
            }
            contentItem: Text {
                text: done.text
                font: done.font
                color: Theme.text
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
        }
    }
}
