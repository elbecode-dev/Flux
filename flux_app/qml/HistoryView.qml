import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Card {
    id: root

    required property var history
    property string unit: "Mbps"
    property real factor: 1
    property real refTs: 0
    signal clearRequested
    signal referenceRequested(real ts, real down, real up, string label)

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
                selected: model.ts === root.refTs
                down: Theme.format(model.down * root.factor)
                up: Theme.format(model.up * root.factor)
                ping: Theme.format(model.ping)
                tooltip: {
                    let text = "<b>" + model.server + "</b><br>" + qsTr("Jitter %1 ms").arg(Theme.format(model.jitter));
                    if (model.loaded >= 0)
                        text += "<br>" + qsTr("Ping unter Last %1 ms · Bufferbloat <b>%2</b>")
                            .arg(Theme.format(model.loaded)).arg(model.bloat);
                    return text + "<br><span style='color:#9aa6c0'>"
                        + (selected ? qsTr("Klick: Referenz entfernen") : qsTr("Klick: als Referenz im Graph")) + "</span>";
                }
                onClicked: root.referenceRequested(model.ts, model.down, model.up, model.date)
            }

            Text {
                anchors.centerIn: parent
                visible: root.history.count === 0
                text: qsTr("Noch keine Messungen")
                color: Theme.muted
                font.pixelSize: 11
            }
        }
    }
}
