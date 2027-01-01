import QtQuick
import QtQuick.Layouts

Item {
    id: root

    property bool header: false
    property bool selected: false
    property string date
    property string tag
    property string down
    property string up
    property string ping
    property string tooltip
    signal clicked

    implicitHeight: header ? 16 : 24

    component Cell: Text {
        Layout.fillWidth: true
        Layout.preferredWidth: 60
        horizontalAlignment: Text.AlignRight
        color: root.header ? Theme.muted : Theme.text
        font.pixelSize: root.header ? 11 : 12
        font.features: { "tnum": 1 }
    }

    // Licht mit leuchtendem Strich links, für Hover und die gewählte Referenz.
    Rectangle {
        anchors.fill: parent
        visible: !root.header && (root.selected || hover.hovered)
        radius: Theme.radius
        border.color: Qt.alpha(Theme.down, 0.42)
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: Qt.alpha(Theme.down, root.selected ? 0.17 : 0.11) }
            GradientStop { position: 1; color: Qt.alpha(Theme.down, 0.03) }
        }

        Rectangle {
            x: 1
            anchors.verticalCenter: parent.verticalCenter
            width: 3
            height: parent.height / 2
            radius: 2
            color: Theme.down
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 8
        anchors.rightMargin: 6
        spacing: 8

        Cell {
            Layout.preferredWidth: 90
            horizontalAlignment: Text.AlignLeft
            text: root.date
            color: Theme.muted
        }
        Cell {
            Layout.preferredWidth: 48
            horizontalAlignment: Text.AlignLeft
            text: root.tag
            color: root.header ? Theme.muted : Theme.text
        }
        Cell { text: root.down }
        Cell { text: root.up }
        Cell { text: root.ping }
    }

    HoverHandler {
        id: hover
        enabled: !root.header
        cursorShape: Qt.PointingHandCursor
    }
    TapHandler {
        enabled: !root.header
        onTapped: root.clicked()
    }
    Tip {
        active: hover.hovered && root.tooltip !== ""
        text: root.tooltip
    }
}
