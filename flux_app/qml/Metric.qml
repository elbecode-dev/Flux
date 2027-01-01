import QtQuick
import QtQuick.Layouts

Card {
    id: root

    required property string label
    required property string unit
    required property real value
    property string glyph
    property color accent: Theme.muted
    property bool live: false
    property bool interactive: false
    property string tip: ""
    property string sideValue: ""
    property string sideLabel: ""
    property color sideColor: Theme.text
    property bool sideChip: false
    property string badge: ""  // nur bei Auffälligkeiten gesetzt
    signal clicked

    Layout.fillWidth: true
    Layout.preferredHeight: 66
    z: badge !== "" ? 1 : 0
    border.color: interactive && hover.hovered ? Qt.alpha(accent, 0.6) : Theme.border

    Accessible.role: interactive ? Accessible.Button : Accessible.StaticText
    Accessible.name: qsTr("%1 %2 %3 %4").arg(label).arg(Theme.format(value)).arg(unit).arg(badge)

    // Sitzt auf dem oberen Rand, damit die Karte selbst ruhig bleibt.
    Rectangle {
        anchors.right: parent.right
        anchors.rightMargin: 10
        anchors.verticalCenter: parent.top
        visible: root.badge !== ""
        width: badgeText.implicitWidth + 12
        height: 16
        radius: 8
        color: Theme.popover
        border.color: Qt.alpha(Theme.warn, 0.6)
        z: 1
        Text {
            id: badgeText
            anchors.centerIn: parent
            text: root.badge
            color: Theme.warn
            font.pixelSize: 10
            font.weight: Font.DemiBold
        }
    }

    HoverHandler {
        id: hover
        cursorShape: root.interactive ? Qt.PointingHandCursor : Qt.ArrowCursor
    }
    TapHandler {
        enabled: root.interactive
        onTapped: root.clicked()
    }
    Tip {
        active: hover.hovered
        text: root.tip
    }

    // Hover-Licht in der Farbe des Messwerts.
    Rectangle {
        anchors.fill: parent
        radius: root.radius
        visible: root.interactive && hover.hovered
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.alpha(root.accent, 0.13) }
            GradientStop { position: 1; color: Qt.alpha(root.accent, 0.03) }
        }
    }

    Column {
        anchors.left: parent.left
        anchors.leftMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        spacing: 4

        Row {
            spacing: 6
            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: 18
                height: 18
                radius: 5
                color: Qt.alpha(root.accent, 0.16)
                Accessible.ignored: true
                Text {
                    anchors.centerIn: parent
                    text: root.glyph
                    color: root.accent
                    font.pixelSize: 11
                    font.weight: Font.Bold
                }
            }
            Text {
                anchors.verticalCenter: parent.verticalCenter
                text: root.label
                color: Theme.muted
                font.pixelSize: 12
            }
        }
        Row {
            spacing: 6
            Text {
                id: number
                text: Theme.format(root.value)
                color: root.live ? root.accent : root.value < 0 ? Theme.muted : Theme.text
                font.pixelSize: 23
                font.weight: Font.Bold
                font.features: { "tnum": 1 }
            }
            Text {
                anchors.baseline: number.baseline
                text: root.unit
                color: Theme.muted
                font.pixelSize: 11
            }
        }
    }

    ColumnLayout {
        anchors.right: parent.right
        anchors.rightMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        spacing: 4
        visible: root.sideValue !== ""

        Rectangle {
            Layout.alignment: Qt.AlignRight
            Layout.preferredWidth: chipText.implicitWidth + 16
            Layout.preferredHeight: 22
            visible: root.sideChip
            radius: height / 2
            color: Qt.alpha(root.sideColor, 0.12)
            border.color: Qt.alpha(root.sideColor, 0.45)
            Text {
                id: chipText
                anchors.centerIn: parent
                text: root.sideValue
                color: root.sideColor
                font.pixelSize: 13
                font.weight: Font.DemiBold
            }
        }
        Text {
            Layout.alignment: Qt.AlignRight
            visible: !root.sideChip
            text: root.sideValue
            color: root.sideColor
            font.pixelSize: 14
            font.weight: Font.DemiBold
            font.features: { "tnum": 1 }
        }
        Text {
            Layout.alignment: Qt.AlignRight
            text: root.sideLabel
            color: Theme.muted
            font.pixelSize: 10
        }
    }
}
