import QtQuick

// Kurze Rückmeldung am unteren Rand; mit Ordner führt ein Klick dorthin.
Rectangle {
    id: root

    property string folder: ""
    signal openRequested(string folder)

    function show(message: string, folder: string) {
        label.text = message;
        root.folder = folder;
        opacity = 1;
        hide.restart();
    }

    width: Math.min(row.implicitWidth + 28, parent.width - 40)
    height: row.implicitHeight + 18
    radius: 10
    color: Theme.popover
    border.color: Theme.borderStrong
    opacity: 0
    visible: opacity > 0
    Behavior on opacity { NumberAnimation { duration: 160 } }
    Accessible.role: Accessible.AlertMessage
    Accessible.name: label.text

    Row {
        id: row
        anchors.centerIn: parent
        spacing: 8
        Rectangle {
            anchors.verticalCenter: parent.verticalCenter
            width: 7
            height: 7
            radius: 4
            color: Theme.success
        }
        Text {
            id: label
            width: Math.min(implicitWidth, root.parent.width - 150)
            textFormat: Text.PlainText
            elide: Text.ElideMiddle
            color: Theme.text
            font.pixelSize: 12
        }
        Text {
            visible: root.folder !== ""
            text: qsTr("Ordner öffnen")
            color: Theme.down
            font.pixelSize: 12
        }
    }

    TapHandler {
        enabled: root.folder !== ""
        onTapped: root.openRequested(root.folder)
    }
    HoverHandler {
        id: hover
        cursorShape: root.folder !== "" ? Qt.PointingHandCursor : Qt.ArrowCursor
    }
    Timer {
        id: hide
        interval: root.folder !== "" ? 5000 : 2200
        onTriggered: if (hover.hovered) restart(); else root.opacity = 0
    }
}
