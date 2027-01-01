import QtQuick
import QtQuick.Layouts

// Eine Zeile unter dem Start-Knopf: Fehler, Hintergrundlast oder »Ergebnis kopieren«.
RowLayout {
    id: root

    required property var backend
    readonly property bool failed: backend.error !== ""
    readonly property string message: failed ? backend.error : backend.warning

    spacing: 6

    Item {
        Layout.fillWidth: true
        visible: root.message === ""
    }
    Text {
        // Nimmt den Platz, den die Zeile hat, und drückt das Fenster nie breiter.
        Layout.fillWidth: true
        Layout.preferredWidth: 0
        visible: root.message !== ""
        text: root.message
        textFormat: Text.PlainText
        color: root.failed ? Theme.error : Theme.warn
        font.pixelSize: 11
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        maximumLineCount: 2
        elide: Text.ElideRight
    }
    Rectangle {
        id: copy
        readonly property bool compact: root.message !== ""

        visible: root.backend.resultReady
        Layout.preferredWidth: content.implicitWidth + 14
        Layout.preferredHeight: 20
        radius: 6
        color: hover.hovered ? Theme.controlHover : "transparent"
        border.color: activeFocus ? Theme.primary : "transparent"
        activeFocusOnTab: true
        Accessible.role: Accessible.Button
        Accessible.name: qsTr("Ergebnis kopieren")
        Accessible.onPressAction: root.backend.copyLastResult()
        Keys.onSpacePressed: root.backend.copyLastResult()
        Keys.onReturnPressed: root.backend.copyLastResult()

        Row {
            id: content
            anchors.centerIn: parent
            spacing: 5
            CopyGlyph {
                anchors.verticalCenter: parent.verticalCenter
                color: hover.hovered ? Theme.text : Theme.muted
            }
            Text {
                visible: !copy.compact
                text: qsTr("Ergebnis kopieren")
                color: hover.hovered ? Theme.text : Theme.muted
                font.pixelSize: 11
            }
        }
        HoverHandler {
            id: hover
            cursorShape: Qt.PointingHandCursor
        }
        TapHandler { onTapped: root.backend.copyLastResult() }
        Tip {
            active: hover.hovered
            text: qsTr("Als Einzeiler kopieren (Strg+C)")
        }
    }
    Item {
        Layout.fillWidth: true
        visible: root.message === ""
    }
}
