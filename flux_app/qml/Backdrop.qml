import QtQuick
import QtQuick.Shapes

// Fensterrahmen mit Umgebungslicht, darauf die abgesetzte Inhaltsfläche.
Rectangle {
    id: root

    property bool framed: true
    property int headerHeight: 40

    color: Theme.chrome
    radius: framed ? 12 : 0
    border.width: framed ? 1 : 0
    border.color: Theme.border

    component Light: ShapePath {
        id: light
        required property color tone
        required property real atX
        required property real atY
        required property real reach

        strokeWidth: -1
        fillGradient: RadialGradient {
            centerX: light.atX * root.width
            centerY: light.atY * root.height
            focalX: centerX
            focalY: centerY
            centerRadius: light.reach * Math.max(root.width, root.height)
            GradientStop { position: 0; color: light.tone }
            GradientStop { position: 0.5; color: Qt.alpha(light.tone, light.tone.a * 0.45) }
            GradientStop { position: 1; color: Qt.alpha(light.tone, 0) }
        }
        PathRectangle {
            width: root.width
            height: root.height
            radius: root.radius
        }
    }

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer

        Light { tone: Qt.alpha(Theme.glow[0], 0.34 * Theme.glowStrength); atX: 0.08; atY: 0; reach: 0.5 }
        Light { tone: Qt.alpha(Theme.glow[1], 0.3 * Theme.glowStrength); atX: 0.95; atY: 0.05; reach: 0.54 }
        Light { tone: Qt.alpha(Theme.glow[2], 0.24 * Theme.glowStrength); atX: 0.6; atY: 1.08; reach: 0.56 }
    }

    Rectangle {
        anchors.fill: parent
        anchors.margins: 8
        anchors.topMargin: root.headerHeight
        radius: Theme.radiusCard
        color: Qt.alpha(Theme.bg, 0.5)
        border.color: Theme.border
    }
}
