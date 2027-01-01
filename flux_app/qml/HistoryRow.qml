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
    property bool summary: false  // Fußzeile mit Durchschnitt oder Bestwert
    readonly property bool plain: header || summary
    signal clicked
    signal copyRequested

    implicitHeight: header ? 16 : summary ? 17 : 24

    component Cell: Text {
        Layout.fillWidth: true
        Layout.preferredWidth: 60
        horizontalAlignment: Text.AlignRight
        color: root.plain ? Theme.muted : Theme.text
        font.pixelSize: root.plain ? 11 : 12
        font.features: { "tnum": 1 }
    }

    // Licht mit leuchtendem Strich links, für Hover und die gewählte Referenz.
    Rectangle {
        anchors.fill: parent
        visible: !root.plain && (root.selected || hover.hovered)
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
            color: root.plain ? Theme.muted : Theme.text
        }
        Cell { text: root.down }
        Cell { text: root.up }
        Cell { text: root.ping }

        // Platz für das Kopier-Symbol, damit die Spalten überall gleich stehen.
        Item {
            Layout.preferredWidth: 14
            Layout.preferredHeight: 12
            CopyGlyph {
                anchors.centerIn: parent
                visible: !root.plain && hover.hovered
                color: root.overCopy ? Theme.text : Theme.muted
            }
        }
    }

    readonly property bool overCopy: hover.hovered && hover.point.position.x > width - 24

    HoverHandler {
        id: hover
        enabled: !root.plain
        cursorShape: Qt.PointingHandCursor
    }
    TapHandler {
        enabled: !root.plain
        onTapped: eventPoint => {
            if (eventPoint.position.x > root.width - 24)
                root.copyRequested();
            else
                root.clicked();
        }
    }
    Tip {
        active: hover.hovered && root.tooltip !== ""
        text: root.overCopy ? qsTr("Als Einzeiler kopieren") : root.tooltip
    }
}
