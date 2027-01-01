import QtQuick

// Zwei versetzte Blätter.
Item {
    id: root

    property color color: Theme.muted

    implicitWidth: 11
    implicitHeight: 12
    Accessible.ignored: true

    Rectangle {
        width: 8
        height: 9
        radius: 2
        color: "transparent"
        border.color: root.color
        opacity: 0.6
    }
    Rectangle {
        x: 3
        y: 3
        width: 8
        height: 9
        radius: 2
        color: Theme.surface
        border.color: root.color
    }
}
