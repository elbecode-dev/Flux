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
    readonly property string unitHint: qsTr("<span style='color:#9aa6c0'>Klick: zwischen Mbps und MB/s wechseln</span>")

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
        + "<span style='color:#9aa6c0'>A+ &lt;5 ms · A &lt;30 · B &lt;60 · C &lt;200 · D &lt;400 · F</span>")
        .arg(backend.bufferbloat).arg(Theme.format(backend.bufferbloatDelta))
        .arg(Theme.format(backend.ping)).arg(Theme.format(backend.loadedPing))

    width: 420
    height: 796
    minimumWidth: 380
    minimumHeight: 740
    visible: true
    title: qsTr("Flux")
    flags: Qt.Window | Qt.FramelessWindowHint
    color: "transparent"

    background: Backdrop {
        framed: window.framed
        headerHeight: titleBar.height
    }

    Shortcut {
        sequences: [StandardKey.Quit]
        onActivated: Qt.quit()
    }

    TitleBar {
        id: titleBar
        anchors.left: parent.left
        anchors.right: parent.right
        appWindow: window
        onAboutRequested: about.open()
    }

    About {
        id: about
        cornerRadius: window.framed ? 12 : 0
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        anchors.topMargin: titleBar.height + 10
        spacing: 12

        ServerPicker {
            Layout.fillWidth: true
            backend: window.backend
        }

        StartButton {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 8
            Layout.preferredWidth: 184
            Layout.preferredHeight: 184
            phase: window.backend.phase
            running: window.backend.running
            progress: window.backend.progress
            liveSpeed: window.backend.liveSpeed * window.factor
            unit: window.backend.unit
            onClicked: window.backend.toggle()
        }

        Text {
            Layout.fillWidth: true
            Layout.preferredHeight: 16
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            text: window.backend.error
            color: Theme.error
            font.pixelSize: 11
        }

        SpeedGraph {
            Layout.fillWidth: true
            Layout.preferredHeight: 118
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

    ResizeGrips {
        anchors.fill: parent
        visible: window.framed
        appWindow: window
    }
}
