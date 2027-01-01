import QtQuick
import QtQuick.Controls.Basic

// Unauffälliger Knopf im Stil der Karten.
Button {
    id: root

    property color tone: Theme.muted
    property color edge: Theme.borderStrong

    implicitHeight: 24
    horizontalPadding: 10
    verticalPadding: 0
    font.pixelSize: 11
    opacity: enabled ? 1 : 0.5

    background: Rectangle {
        radius: Theme.radius
        color: root.hovered ? Theme.controlHover : Theme.control
        border.color: root.visualFocus ? Theme.primary : root.edge
    }
    contentItem: Text {
        text: root.text
        font: root.font
        color: root.tone
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
}
