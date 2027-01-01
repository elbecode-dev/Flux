import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

RowLayout {
    id: root

    required property var backend
    readonly property bool popupOpen: combo.popup.visible
    signal addRequested

    spacing: 8

    ComboBox {
        id: combo
        enabled: !root.backend.running
        Layout.fillWidth: true
        Layout.preferredHeight: 34
        model: root.backend.servers
        currentIndex: root.backend.serverIndex
        onActivated: index => root.backend.serverIndex = index
        font.pixelSize: 12
        Accessible.name: qsTr("Server")

        background: Rectangle {
            radius: Theme.radius
            color: combo.hovered ? Theme.controlHover : Theme.control
            border.color: combo.visualFocus || combo.popup.visible ? Theme.primary : Theme.borderStrong
        }
        contentItem: Text {
            leftPadding: 12
            rightPadding: 28
            text: combo.displayText
            textFormat: Text.PlainText
            font: combo.font
            color: combo.enabled ? Theme.text : Theme.muted
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        indicator: Text {
            x: combo.width - width - 12
            anchors.verticalCenter: parent.verticalCenter
            text: "⌄"
            color: Theme.muted
            font.pixelSize: 14
        }
        delegate: ItemDelegate {
            id: option
            required property string modelData
            required property int index
            width: ListView.view.width
            height: 30
            highlighted: combo.highlightedIndex === index
            contentItem: Text {
                text: option.modelData
                textFormat: Text.PlainText
                color: combo.currentIndex === option.index ? Theme.down : Theme.text
                leftPadding: 6
                font.pixelSize: 12
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }
            background: Rectangle {
                radius: 6
                color: option.highlighted ? Qt.alpha(Theme.primary, 0.16) : "transparent"
            }
        }
        popup: Popup {
            y: combo.height + 4
            width: combo.width
            padding: 4
            contentItem: Column {
                ListView {
                    width: parent.width
                    height: Math.min(contentHeight, 300)
                    clip: true
                    model: combo.delegateModel
                    currentIndex: combo.highlightedIndex
                }
                Rectangle {
                    width: parent.width
                    height: 1
                    color: Theme.border
                }
                ItemDelegate {
                    id: add
                    width: parent.width
                    height: 30
                    text: qsTr("+ Eigenen Server …")
                    onClicked: {
                        combo.popup.close();
                        root.addRequested();
                    }
                    contentItem: Text {
                        leftPadding: 6
                        text: add.text
                        color: Theme.muted
                        font.pixelSize: 12
                        verticalAlignment: Text.AlignVCenter
                    }
                    background: Rectangle {
                        radius: 6
                        color: add.hovered || add.visualFocus ? Qt.alpha(Theme.primary, 0.16) : "transparent"
                    }
                }
            }
            background: Rectangle {
                radius: 10
                color: Theme.popover
                border.color: Theme.borderStrong
            }
        }
    }

    Rectangle {
        id: network
        Layout.preferredWidth: networkRow.implicitWidth + 18
        Layout.preferredHeight: 24
        visible: root.backend.network !== ""
        radius: height / 2
        color: Qt.alpha(Theme.down, 0.12)
        border.color: activeFocus ? Theme.primary : Qt.alpha(Theme.down, 0.4)
        activeFocusOnTab: true
        Keys.onSpacePressed: root.backend.copyIp()
        Keys.onReturnPressed: root.backend.copyIp()

        Row {
            id: networkRow
            anchors.centerIn: parent
            spacing: 6
            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: 6
                height: 6
                radius: 3
                color: Theme.down
            }
            Text {
                text: root.backend.network
                color: Theme.down
                font.pixelSize: 11
                font.weight: Font.DemiBold
            }
        }
        HoverHandler {
            id: networkHover
            cursorShape: Qt.PointingHandCursor
            // Erst beim Hinsehen nachfragen, vorher verlässt nichts den Rechner.
            onHoveredChanged: if (hovered) root.backend.requestNetworkInfo()
        }
        onActiveFocusChanged: if (activeFocus) root.backend.requestNetworkInfo()
        TapHandler { onTapped: root.backend.copyIp() }
        Tip {
            active: networkHover.hovered || network.activeFocus
            text: {
                const info = root.backend.netInfo;
                let text = qsTr("Standardroute über <b>%1</b> (%2)")
                    .arg(root.backend.networkInterface).arg(root.backend.network);
                if (info.loading)
                    return text + "<br>" + qsTr("Anbieter wird ermittelt …");
                if (info.isp !== "")
                    text += "<br>" + qsTr("Anbieter: <b>%1</b>").arg(Theme.richSafe(info.isp));
                if (info.protocols !== "")
                    text += "<br>" + qsTr("Protokoll: %1").arg(info.protocols)
                        + (info.via !== "" ? qsTr(" (verbunden über %1)").arg(info.via) : "");
                if (info.maskedIp !== "")
                    text += "<br>" + qsTr("Öffentliche IP: %1").arg(info.maskedIp)
                        + "<br><span style='color:" + Theme.muted + "'>" + qsTr("Klick: vollständige IP kopieren") + "</span>";
                return text;
            }
        }
        Accessible.role: Accessible.Button
        Accessible.name: qsTr("Verbindung: %1. Öffentliche IP kopieren").arg(root.backend.network)
        Accessible.onPressAction: root.backend.copyIp()
    }

    Button {
        id: refresh
        Layout.preferredWidth: 34
        Layout.preferredHeight: 34
        enabled: !root.backend.discovering && !root.backend.running
        onClicked: root.backend.refreshServers()
        Accessible.name: qsTr("Serverliste aktualisieren")
        Tip {
            active: refresh.hovered
            text: qsTr("Server neu prüfen und sortieren (R)")
        }

        background: Rectangle {
            radius: Theme.radius
            color: refresh.hovered ? Theme.controlHover : Theme.control
            border.color: refresh.visualFocus ? Theme.primary : Theme.borderStrong
        }
        contentItem: Text {
            id: refreshIcon
            text: "↻"
            color: refresh.enabled ? Theme.text : Theme.muted
            font.pixelSize: 16
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            RotationAnimator on rotation {
                running: root.backend.discovering && root.visible
                from: 0
                to: 360
                duration: 900
                loops: Animation.Infinite
                onStopped: refreshIcon.rotation = 0
            }
        }
    }
}
