import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Card {
    id: root

    required property var history
    property string unit: "Mbps"
    property real factor: 1
    property real refTs: 0
    property var summary: ({ count: 0 })
    readonly property bool menuOpen: exportMenu.visible
    signal clearRequested
    signal referenceRequested(real ts, real down, real up, string label)
    signal copyRequested(real ts)
    signal exportRequested(string kind)

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 6

        RowLayout {
            Layout.fillWidth: true
            Text {
                Layout.fillWidth: true
                text: qsTr("Verlauf")
                color: Theme.text
                font.pixelSize: 13
                font.weight: Font.DemiBold
            }
            TextButton {
                id: exportButton
                visible: root.history.count > 0
                text: qsTr("Export")
                onClicked: exportMenu.popup(exportButton, 0, exportButton.height + 4)

                Menu {
                    id: exportMenu
                    padding: 4
                    implicitWidth: 120
                    background: Rectangle {
                        radius: 10
                        color: Theme.popover
                        border.color: Theme.borderStrong
                    }
                    component Choice: MenuItem {
                        id: choice
                        implicitHeight: 28
                        contentItem: Text {
                            text: choice.text
                            color: Theme.text
                            font.pixelSize: 12
                            verticalAlignment: Text.AlignVCenter
                        }
                        background: Rectangle {
                            radius: 6
                            color: choice.highlighted ? Qt.alpha(Theme.primary, 0.16) : "transparent"
                        }
                    }
                    Choice {
                        text: qsTr("Als CSV")
                        onTriggered: root.exportRequested("csv")
                    }
                    Choice {
                        text: qsTr("Als JSON")
                        onTriggered: root.exportRequested("json")
                    }
                }
            }
            Button {
                id: clearButton
                property bool armed: false
                visible: root.history.count > 0
                Layout.preferredHeight: 22
                horizontalPadding: 8
                verticalPadding: 0
                text: armed ? qsTr("Wirklich leeren?") : qsTr("Leeren")
                font.pixelSize: 11
                onClicked: {
                    if (armed)
                        root.clearRequested();
                    armed = !armed;
                }
                background: Rectangle {
                    radius: Theme.radius
                    color: clearButton.hovered ? Theme.controlHover : Theme.control
                    border.color: clearButton.armed ? Theme.error : Theme.borderStrong
                }
                contentItem: Text {
                    text: clearButton.text
                    font: clearButton.font
                    color: clearButton.armed ? Theme.error : Theme.muted
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                Timer {
                    interval: 3000
                    running: clearButton.armed
                    onTriggered: clearButton.armed = false
                }
            }
        }

        HistoryRow {
            Layout.fillWidth: true
            Layout.leftMargin: -8
            visible: root.history.count > 0
            header: true
            date: qsTr("Zeit")
            tag: qsTr("Server")
            down: "↓ " + root.unit
            summary: false
            up: "↑ " + root.unit
            ping: qsTr("Ping")
        }

        ListView {
            id: list
            Layout.fillWidth: true
            Layout.leftMargin: -8
            Layout.fillHeight: true
            clip: true
            model: root.history
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar {}

            delegate: HistoryRow {
                required property var model
                width: ListView.view.width
                date: model.date
                tag: model.tag
                Accessible.name: date + " " + tag
                selected: model.ts === root.refTs
                down: Theme.format(model.down * root.factor)
                up: Theme.format(model.up * root.factor)
                ping: Theme.format(model.ping)
                tooltip: {
                    let text = "<b>" + Theme.richSafe(model.server) + "</b><br>" + qsTr("Jitter %1 ms").arg(Theme.format(model.jitter));
                    if (model.loss > 0)
                        text += "<br>" + qsTr("Paketverlust %1 %").arg(model.loss.toFixed(1));
                    if (model.loaded >= 0)
                        text += "<br>" + qsTr("Ping unter Last %1 ms · Bufferbloat <b>%2</b>")
                            .arg(Theme.format(model.loaded)).arg(model.bloat);
                    return text + "<br><span style='color:" + Theme.muted + "'>"
                        + (selected ? qsTr("Klick: Referenz entfernen") : qsTr("Klick: als Referenz im Graph")) + "</span>";
                }
                onClicked: root.referenceRequested(model.ts, model.down, model.up, model.date)
                onCopyRequested: root.copyRequested(model.ts)
            }

            Column {
                anchors.centerIn: parent
                visible: root.history.count === 0
                spacing: 4
                Mascot {
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: 44
                    height: 44
                    visible: list.height > 64
                }
                Text {
                    text: qsTr("Noch keine Messungen")
                    color: Theme.muted
                    font.pixelSize: 11
                }
            }
        }

        // Durchschnitt und Bestwert, spaltengenau unter der Tabelle.
        ColumnLayout {
            Layout.fillWidth: true
            Layout.leftMargin: -8
            // In sehr niedrigen Fenstern gehört der Platz den Messungen.
            visible: root.summary.count > 1 && root.height >= 150
            spacing: 0

            component Summary: HistoryRow {
                required property string kind
                Layout.fillWidth: true
                summary: true
                down: Theme.format(root.summary[kind + "_down"] * root.factor)
                up: Theme.format(root.summary[kind + "_up"] * root.factor)
                ping: Theme.format(root.summary[kind + "_ping"])
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.leftMargin: 8
                Layout.bottomMargin: 3
                Layout.preferredHeight: 1
                color: Theme.border
            }
            Summary {
                kind: "avg"
                date: qsTr("Ø letzte %1").arg(root.summary.count)
            }
            Summary {
                kind: "best"
                date: qsTr("Bestwert")
            }
        }
    }
}
