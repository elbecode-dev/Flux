import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

ApplicationWindow {
    id: window

    required property var backend
    readonly property bool framed: visibility !== Window.Maximized && visibility !== Window.FullScreen
    readonly property real factor: backend.unitFactor
    readonly property bool downloading: backend.running && backend.phase === "download"
    readonly property bool uploading: backend.running && backend.phase === "upload"
    readonly property bool hasResult: !backend.running && backend.download >= 0
    readonly property string unitHint: qsTr("<span style='color:%1'>Klick: zwischen Mbps und MB/s wechseln</span>")
        .arg(Theme.muted)

    readonly property string downloadTip: {
        if (!hasResult)
            return unitHint;
        const mbps = backend.download;
        const streams = Math.floor(mbps / 25);
        const row = (what, value) => "<tr><td>" + what + "&nbsp;&nbsp;&nbsp;</td><td align='right'><b>" + value + "</b></td></tr>";
        return "<table cellspacing='2'>"
            + row(qsTr("50-GB-Spiel"), "≈ " + Theme.duration(50e9 * 8 / (mbps * 1e6)))
            + row(qsTr("10-GB-ISO"), "≈ " + Theme.duration(10e9 * 8 / (mbps * 1e6)))
            + row(qsTr("4K-Streams (25 Mbps)"), streams > 0 ? qsTr("%1 parallel").arg(streams) : qsTr("reicht nicht"))
            + "</table><br>" + unitHint;
    }
    readonly property string bloatTip: backend.bufferbloat === "" ? "" : qsTr(
        "<b>Bufferbloat %1</b>: Der Ping steigt unter Last um %2 ms (%3 → %4 ms).<br>"
        + "<span style='color:%5'>A+ &lt;5 ms · A &lt;30 · B &lt;60 · C &lt;200 · D &lt;400 · F</span>")
        .arg(backend.bufferbloat).arg(Theme.format(backend.bufferbloatDelta))
        .arg(Theme.format(backend.ping)).arg(Theme.format(backend.loadedPing))
        .arg(Theme.muted)

    // Start-Knopf und Graph geben nach, wenn das Fenster niedrig ist.
    readonly property int startSize: Math.max(140, Math.min(184, height - 652))
    readonly property bool popupOpen: about.opened || settings.opened || serverDialog.opened || picker.popupOpen
                                      || historyView.menuOpen
    // Die Leertaste gehört dem Test, außer ein anderes Element hat den Tastaturfokus.
    readonly property bool spaceFree: {
        const item = activeFocusItem;
        return !item || item === startButton || !(item.visualFocus ?? item.activeFocusOnTab);
    }

    width: 420
    height: 860
    minimumWidth: 380
    minimumHeight: 720
    visible: true
    title: qsTr("Flux")
    flags: Qt.Window | Qt.FramelessWindowHint
    color: "transparent"

    background: Backdrop {
        framed: window.framed
        headerHeight: titleBar.height
    }

    Binding { target: Theme; property: "appearance"; value: window.backend.appearance }
    Binding { target: Theme; property: "scheme"; value: window.backend.colorTheme }
    Binding { target: Theme; property: "desktopAccent"; value: window.backend.desktopAccent }

    Shortcut {
        sequences: [StandardKey.Quit]
        onActivated: Qt.quit()
    }
    Shortcut {
        sequence: "Space"
        autoRepeat: false
        enabled: !window.popupOpen && window.spaceFree
        onActivated: window.backend.toggle()
    }
    Shortcut {
        sequence: "R"
        autoRepeat: false
        enabled: !window.popupOpen && !window.backend.running
        onActivated: window.backend.refreshServers()
    }
    Shortcut {
        sequences: [StandardKey.Copy]
        enabled: !window.popupOpen
        onActivated: window.backend.copyLastResult()
    }
    // Dialoge und Menüs schließen sich selbst mit Esc; sonst löst es die Referenzlinie.
    Shortcut {
        sequence: "Escape"
        enabled: !window.popupOpen && window.backend.refTs > 0
        onActivated: window.backend.clearReference()
    }

    Connections {
        target: window.backend
        function onToast(message: string, folder: string) {
            toast.show(message, folder);
        }
    }

    TitleBar {
        id: titleBar
        anchors.left: parent.left
        anchors.right: parent.right
        appWindow: window
        onAboutRequested: about.open()
        onSettingsRequested: settings.open()
        mood: window.backend.running ? "busy" : window.backend.resultReady ? "happy" : "calm"
    }

    About {
        id: about
        cornerRadius: window.framed ? 12 : 0
    }

    SettingsDialog {
        id: settings
        backend: window.backend
        cornerRadius: window.framed ? 12 : 0
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        anchors.topMargin: titleBar.height + 10
        spacing: 12

        ServerPicker {
            id: picker
            Layout.fillWidth: true
            backend: window.backend
            onAddRequested: serverDialog.open()
        }

        StartButton {
            id: startButton
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 8
            Layout.preferredWidth: window.startSize
            Layout.preferredHeight: window.startSize
            phase: window.backend.phase
            running: window.backend.running
            progress: window.backend.progress
            liveSpeed: window.backend.liveSpeed * window.factor
            unit: window.backend.unit
            onClicked: window.backend.toggle()
        }

        StatusLine {
            Layout.fillWidth: true
            Layout.minimumHeight: 20
            backend: window.backend
        }

        SpeedGraph {
            Layout.fillWidth: true
            Layout.preferredHeight: window.height < 770 ? 96 : 118
            backend: window.backend
        }

        GridLayout {
            Layout.fillWidth: true
            columns: 2
            columnSpacing: 8
            rowSpacing: 8
            uniformCellWidths: true

            Metric {
                label: qsTr("Download")
                glyph: "↓"
                unit: window.backend.unit
                value: (window.downloading ? window.backend.liveSpeed : window.backend.download) * window.factor
                live: window.downloading
                accent: Theme.down
                interactive: true
                tip: window.downloadTip
                onClicked: window.backend.toggleUnit()
            }
            Metric {
                label: qsTr("Upload")
                glyph: "↑"
                unit: window.backend.unit
                value: (window.uploading ? window.backend.liveSpeed : window.backend.upload) * window.factor
                live: window.uploading
                accent: Theme.up
                interactive: true
                tip: window.unitHint
                onClicked: window.backend.toggleUnit()
            }
            Metric {
                label: qsTr("Ping")
                glyph: "⇄"
                accent: Theme.primary
                unit: qsTr("ms")
                value: window.backend.ping
                sideValue: window.backend.loadedPing >= 0 ? qsTr("%1 ms").arg(Theme.format(window.backend.loadedPing)) : ""
                sideLabel: qsTr("unter Last")
                tip: window.bloatTip
                badge: window.backend.packetLoss > 0
                       ? qsTr("%1 % Verlust").arg(window.backend.packetLoss.toFixed(1)) : ""
            }
            Metric {
                label: qsTr("Jitter")
                glyph: "≈"
                accent: Theme.warn
                unit: qsTr("ms")
                value: window.backend.jitter
                sideValue: window.backend.bufferbloat
                sideLabel: qsTr("Bufferbloat")
                sideChip: true
                sideColor: Theme.gradeColor(window.backend.bufferbloat)
                tip: window.bloatTip
            }
        }

        HistoryView {
            id: historyView
            summary: window.backend.history.summary
            onCopyRequested: ts => window.backend.copyResult(ts)
            onExportRequested: kind => window.backend.exportHistory(kind)
            Layout.fillWidth: true
            Layout.fillHeight: true
            history: window.backend.history
            unit: window.backend.unit
            factor: window.factor
            refTs: window.backend.refTs
            onClearRequested: window.backend.clearHistory()
            onReferenceRequested: (ts, down, up, label) => window.backend.toggleReference(ts, down, up, label)
        }
    }

    ServerDialog {
        id: serverDialog
        backend: window.backend
        cornerRadius: window.framed ? 12 : 0
    }

    Toast {
        id: toast
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 22
        onOpenRequested: folder => window.backend.openFolder(folder)
    }

    ResizeGrips {
        anchors.fill: parent
        visible: window.framed
        appWindow: window
    }
}
