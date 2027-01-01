import QtQuick

Item {
    id: root

    required property var appWindow
    readonly property int edge: 5
    readonly property int corner: 12

    component Grip: MouseArea {
        required property int edges
        acceptedButtons: Qt.LeftButton
        hoverEnabled: true
        onPressed: root.appWindow.startSystemResize(edges)
    }

    Grip {
        edges: Qt.TopEdge
        cursorShape: Qt.SizeVerCursor
        x: root.corner
        width: root.width - 2 * root.corner
        height: root.edge
    }
    Grip {
        edges: Qt.BottomEdge
        cursorShape: Qt.SizeVerCursor
        x: root.corner
        y: root.height - root.edge
        width: root.width - 2 * root.corner
        height: root.edge
    }
    Grip {
        edges: Qt.LeftEdge
        cursorShape: Qt.SizeHorCursor
        y: root.corner
        width: root.edge
        height: root.height - 2 * root.corner
    }
    Grip {
        edges: Qt.RightEdge
        cursorShape: Qt.SizeHorCursor
        x: root.width - root.edge
        y: root.corner
        width: root.edge
        height: root.height - 2 * root.corner
    }
    Grip {
        edges: Qt.TopEdge | Qt.LeftEdge
        cursorShape: Qt.SizeFDiagCursor
        width: root.corner
        height: root.edge
    }
    Grip {
        edges: Qt.TopEdge | Qt.RightEdge
        cursorShape: Qt.SizeBDiagCursor
        x: root.width - root.corner
        width: root.corner
        height: root.edge
    }
    Grip {
        edges: Qt.BottomEdge | Qt.LeftEdge
        cursorShape: Qt.SizeBDiagCursor
        y: root.height - root.corner
        width: root.corner
        height: root.corner
    }
    Grip {
        edges: Qt.BottomEdge | Qt.RightEdge
        cursorShape: Qt.SizeFDiagCursor
        x: root.width - root.corner
        y: root.height - root.corner
        width: root.corner
        height: root.corner
    }
}
