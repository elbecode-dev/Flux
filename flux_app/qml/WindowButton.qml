import QtQuick
import QtQuick.Shapes

Rectangle {
    id: root

    required property string glyph
    required property string label
    signal clicked

    implicitWidth: 28
    implicitHeight: 26
    radius: Theme.radius
    color: mouse.pressed ? Theme.track : mouse.containsMouse ? Theme.controlHover : "transparent"
    border.color: activeFocus ? Theme.primary : "transparent"

    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: label
    Accessible.onPressAction: root.clicked()
    Keys.onReturnPressed: root.clicked()
    Keys.onEnterPressed: root.clicked()
    Keys.onSpacePressed: root.clicked()

    Shape {
        anchors.centerIn: parent
        width: 16
        height: 16
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: Theme.text
            strokeWidth: 1.3
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            PathSvg {
                path: root.glyph === "min" ? "M3.5,8 H12.5"
                    : root.glyph === "info" ? "M2.5,8 A5.5,5.5 0 1 0 13.5,8 A5.5,5.5 0 1 0 2.5,8 M8,7.5 V11 M8,5 V5.2"
                    : root.glyph === "settings"
                      ? "M2.5,5 H8.4 M11.6,5 H13.5 M8.4,5 a1.6,1.6 0 1 0 3.2,0 a1.6,1.6 0 1 0 -3.2,0 "
                        + "M2.5,11 H4.4 M7.6,11 H13.5 M4.4,11 a1.6,1.6 0 1 0 3.2,0 a1.6,1.6 0 1 0 -3.2,0"
                    : "M4,4 L12,12 M12,4 L4,12"
            }
        }
    }

    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}
