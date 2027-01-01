import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

RowLayout {
    id: root

    required property var backend

    spacing: 8
    enabled: !backend.running

    ComboBox {
        id: combo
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
            implicitHeight: Math.min(contentItem.implicitHeight + 8, 340)
            contentItem: ListView {
                clip: true
                implicitHeight: contentHeight
                model: combo.delegateModel
                currentIndex: combo.highlightedIndex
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
        border.color: Qt.alpha(Theme.down, 0.4)
        enabled: true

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
        }
        Tip {
            active: networkHover.hovered
            text: qsTr("Standardroute über <b>%1</b> (%2)").arg(root.backend.networkInterface).arg(root.backend.network)
        }
        Accessible.role: Accessible.StaticText
        Accessible.name: qsTr("Verbindung: %1").arg(root.backend.network)
    }

    Button {
        id: refresh
        Layout.preferredWidth: 34
        Layout.preferredHeight: 34
        enabled: !root.backend.discovering
        onClicked: root.backend.refreshServers()
        Accessible.name: qsTr("Serverliste aktualisieren")
        Tip {
            active: refresh.hovered
            text: qsTr("Serverliste aktualisieren")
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
