import QtQuick
import QtQuick.Controls.Basic

// Auswahlknopf wie in TaskDeck, für Farbthemen mit zweifarbigem Punkt.
Button {
    id: root

    property bool selected: false
    property var dots: []  // zwei Farben oder leer
    property color tint: Theme.primary

    implicitHeight: 28
    leftPadding: dots.length > 0 ? 9 : 12
    rightPadding: 12
    verticalPadding: 0
    font.pixelSize: 11
    hoverEnabled: true
    Accessible.role: Accessible.RadioButton
    Accessible.name: text
    Accessible.checked: selected

    HoverHandler { cursorShape: Qt.PointingHandCursor }

    background: Rectangle {
        radius: height / 2
        color: root.selected ? Qt.alpha(root.tint, 0.18) : root.hovered ? Theme.controlHover : "transparent"
        border.width: root.selected || root.visualFocus ? 2 : 1
        border.color: root.visualFocus ? Theme.text : root.selected ? root.tint : Theme.borderStrong
    }
    contentItem: Row {
        spacing: 7

        Item {
            visible: root.dots.length > 0
            width: 14
            height: 14
            anchors.verticalCenter: parent.verticalCenter

            Rectangle {
                width: 13
                height: 13
                radius: 6.5
                color: root.dots[0] ?? "transparent"
            }
            Rectangle {
                x: 6
                y: 6
                width: 8
                height: 8
                radius: 4
                color: root.dots[1] ?? "transparent"
            }
        }
        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: root.text
            font: root.font
            color: Theme.text
        }
    }
}
