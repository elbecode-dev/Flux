import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Effects
import QtQuick.Shapes

AbstractButton {
    id: root

    required property string phase
    required property bool running
    required property real progress
    required property real liveSpeed
    property string unit: "Mbps"

    readonly property color accent: phase === "upload" ? Theme.up
                                  : phase === "ping" || phase === "check" ? Theme.text : Theme.down
    readonly property bool measuring: running && (phase === "download" || phase === "upload")

    implicitWidth: 184
    implicitHeight: 184
    hoverEnabled: true
    scale: down ? 0.97 : 1
    Behavior on scale { NumberAnimation { duration: 90 } }
    Accessible.name: running ? qsTr("Test abbrechen") : qsTr("Test starten")

    HoverHandler { cursorShape: Qt.PointingHandCursor }

    background: Item {
        RectangularShadow {
            anchors.fill: parent
            anchors.margins: 3
            radius: width / 2
            blur: root.hovered ? 36 : 26
            color: Qt.alpha(root.running ? root.accent : Theme.primary, root.hovered ? 0.45 : 0.3)
        }

        Shape {
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer

            // In Ruhe der Verlauf der Hauptaktion, während der Messung eine Karte.
            ShapePath {
                strokeWidth: root.visualFocus ? 2 : 1
                strokeColor: root.visualFocus ? Theme.text : Theme.borderStrong
                fillGradient: LinearGradient {
                    x1: 0
                    y1: 0
                    x2: root.running ? 0 : root.width
                    y2: root.running ? root.height : 0
                    GradientStop {
                        position: 0
                        color: root.running ? Theme.surfaceTop
                             : root.hovered ? Qt.lighter(Theme.actionFrom, 1.12) : Theme.actionFrom
                    }
                    GradientStop {
                        position: 1
                        color: root.running ? Theme.surface
                             : root.hovered ? Qt.lighter(Theme.actionTo, 1.12) : Theme.actionTo
                    }
                }
                PathAngleArc {
                    centerX: root.width / 2
                    centerY: root.height / 2
                    radiusX: root.width / 2 - 3
                    radiusY: radiusX
                    sweepAngle: 360
                }
            }
            ShapePath {
                strokeWidth: 3
                strokeColor: root.running ? root.accent : "transparent"
                fillColor: "transparent"
                capStyle: ShapePath.RoundCap
                PathAngleArc {
                    centerX: root.width / 2
                    centerY: root.height / 2
                    radiusX: root.width / 2 - 3
                    radiusY: radiusX
                    startAngle: -90
                    sweepAngle: Math.max(0.1, 360 * root.progress)
                }
            }
        }
    }

    contentItem: Item {
        Column {
            anchors.centerIn: parent
            spacing: 4

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: {
                    if (root.measuring)
                        return Theme.format(root.liveSpeed);
                    if (root.running)
                        return root.phase === "check" ? qsTr("Frei?") : qsTr("Ping");
                    if (root.phase === "done" || root.phase === "error")
                        return qsTr("Nochmal");
                    return qsTr("Start");
                }
                color: root.running ? Theme.text : "white"
                font.pixelSize: root.measuring ? 44 : 28
                font.weight: Font.Bold
                font.features: { "tnum": 1 }
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                visible: root.running
                text: root.hovered ? qsTr("abbrechen")
                    : root.phase === "upload" ? "↑ " + root.unit
                    : root.phase === "download" ? "↓ " + root.unit
                    : root.phase === "check" ? qsTr("Leitung …") : qsTr("Latenz …")
                color: root.hovered ? Theme.muted : root.accent
                font.pixelSize: 12
            }
        }
    }
}
