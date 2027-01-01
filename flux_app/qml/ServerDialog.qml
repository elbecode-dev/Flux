import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// Eigene LibreSpeed- oder OpenSpeedTest-Server eintragen und wieder entfernen.
Popup {
    id: root

    required property var backend
    property int cornerRadius: 12
    property string problem: ""

    parent: Overlay.overlay
    anchors.centerIn: parent
    width: 340
    padding: 20
    modal: true
    focus: true

    onAboutToShow: problem = ""
    onOpened: address.forceActiveFocus()

    function submit() {
        if (backend.detecting || address.text.trim() === "")
            return;
        problem = "";
        backend.addServer(name.text, address.text);
    }

    Connections {
        target: root.backend
        function onServerAdded(problem: string) {
            root.problem = problem;
            if (problem === "") {
                name.clear();
                address.clear();
                root.close();
            }
        }
    }

    Overlay.modal: Rectangle {
        radius: root.cornerRadius
        color: Theme.overlay
    }
    background: Rectangle {
        radius: Theme.radiusCard
        color: Theme.popover
        border.color: Theme.borderStrong
    }

    component Field: TextField {
        id: field
        Layout.fillWidth: true
        Layout.preferredHeight: 32
        color: Theme.text
        placeholderTextColor: Theme.muted
        selectionColor: Theme.primary
        font.pixelSize: 12
        leftPadding: 10
        background: Rectangle {
            radius: Theme.radius
            color: Theme.control
            border.color: field.activeFocus ? Theme.primary : Theme.borderStrong
        }
        onAccepted: root.submit()
    }

    contentItem: ColumnLayout {
        spacing: 10

        Text {
            text: qsTr("Eigener Server")
            color: Theme.text
            font.pixelSize: 15
            font.weight: Font.Bold
        }
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            text: qsTr("LibreSpeed oder OpenSpeedTest, zum Beispiel für Messungen im Heimnetz.")
            color: Theme.muted
            font.pixelSize: 11
        }
        Field {
            id: address
            placeholderText: qsTr("Adresse, z. B. 192.168.1.10:3000")
            Accessible.name: qsTr("Adresse")
        }
        Field {
            id: name
            placeholderText: qsTr("Name (optional)")
            maximumLength: 40
            Accessible.name: qsTr("Name")
        }
        Text {
            Layout.fillWidth: true
            visible: root.problem !== ""
            wrapMode: Text.WordWrap
            text: root.problem
            color: Theme.error
            font.pixelSize: 11
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Item { Layout.fillWidth: true }
            TextButton {
                text: qsTr("Schließen")
                onClicked: root.close()
            }
            TextButton {
                text: root.backend.detecting ? qsTr("Prüfe …") : qsTr("Hinzufügen")
                enabled: !root.backend.detecting && address.text.trim() !== ""
                tone: Theme.text
                onClicked: root.submit()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 1
            visible: list.count > 0
            color: Theme.border
        }
        Repeater {
            id: list
            model: root.backend.customServers
            delegate: RowLayout {
                id: entry
                required property var modelData
                Layout.fillWidth: true
                spacing: 8
                Column {
                    Layout.fillWidth: true
                    Text {
                        width: parent.width
                        elide: Text.ElideRight
                        textFormat: Text.PlainText
                        text: entry.modelData.name
                        color: Theme.text
                        font.pixelSize: 12
                    }
                    Text {
                        width: parent.width
                        elide: Text.ElideMiddle
                        textFormat: Text.PlainText
                        text: entry.modelData.url
                        color: Theme.muted
                        font.pixelSize: 10
                    }
                }
                WindowButton {
                    glyph: "close"
                    label: qsTr("%1 entfernen").arg(entry.modelData.name)
                    onClicked: root.backend.removeServer(entry.modelData.url)
                }
            }
        }
    }
}
