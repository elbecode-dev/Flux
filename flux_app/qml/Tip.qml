import QtQuick
import QtQuick.Controls.Basic

ToolTip {
    id: root

    property bool active: false
    property bool shown: false

    visible: shown && text !== ""
    x: parent ? Math.round((parent.width - width) / 2) : 0
    y: parent ? parent.height + 6 : 0
    padding: 9
    margins: 6
    timeout: 12000
    onActiveChanged: if (!active)
        shown = false

    Timer {
        interval: 450
        running: root.active
        onTriggered: root.shown = true
    }

    contentItem: Text {
        text: root.text
        textFormat: Text.RichText
        color: Theme.text
        font.pixelSize: 11
        lineHeight: 1.1
    }
    background: Rectangle {
        radius: 8
        color: Theme.popover
        border.color: Theme.borderStrong
    }
}
