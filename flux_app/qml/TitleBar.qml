import QtQuick

Item {
    id: root

    required property var appWindow
    property string mood: "calm"
    signal aboutRequested
    signal settingsRequested
    readonly property bool maximized: appWindow.visibility === Window.Maximized

    function toggleMaximized() {
        if (maximized)
            appWindow.showNormal();
        else
            appWindow.showMaximized();
    }

    implicitHeight: 40

    // Nur links der Fensterknöpfe, damit Klicks dort weder ziehen noch maximieren.
    Item {
        anchors.fill: parent
        anchors.rightMargin: buttons.width + 16
        DragHandler {
            target: null
            onActiveChanged: if (active) root.appWindow.startSystemMove()
        }
        TapHandler {
            onDoubleTapped: root.toggleMaximized()
        }
    }

    Row {
        anchors.left: parent.left
        anchors.leftMargin: 16
        anchors.verticalCenter: parent.verticalCenter
        spacing: 9

        // Fluxi schaut beim Messen mit; Anstupsen freut.
        Mascot {
            anchors.verticalCenter: parent.verticalCenter
            width: 26
            height: 26
            mood: tickle.running ? "happy" : root.mood
            TapHandler { onTapped: tickle.restart() }
            Timer {
                id: tickle
                interval: 1200
            }
        }
        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: root.appWindow.title
            color: Theme.text
            font.pixelSize: 13
            font.weight: Font.DemiBold
        }
    }

    Row {
        id: buttons
        anchors.right: parent.right
        anchors.rightMargin: 8
        anchors.verticalCenter: parent.verticalCenter
        spacing: 4

        WindowButton {
            glyph: "settings"
            label: qsTr("Einstellungen")
            onClicked: root.settingsRequested()
        }
        WindowButton {
            glyph: "info"
            label: qsTr("Über Flux")
            onClicked: root.aboutRequested()
        }
        WindowButton {
            glyph: "min"
            label: qsTr("Minimieren")
            onClicked: root.appWindow.showMinimized()
        }
        WindowButton {
            glyph: "close"
            label: qsTr("Schließen")
            onClicked: root.appWindow.close()
        }
    }
}
