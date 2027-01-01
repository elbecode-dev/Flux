import QtQuick

Rectangle {
    radius: Theme.radiusCard
    border.color: Theme.border
    gradient: Gradient {
        GradientStop { position: 0; color: Qt.alpha(Theme.surfaceTop, 0.86) }
        GradientStop { position: 1; color: Qt.alpha(Theme.surface, 0.86) }
    }
}
