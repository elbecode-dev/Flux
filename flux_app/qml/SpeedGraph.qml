import QtQuick

Card {
    id: root

    required property var backend

    property var downPoints: []
    property var upPoints: []
    property real peak: 0
    readonly property real planDown: backend.planDownload
    readonly property real planUp: backend.planUpload
    readonly property bool hasPlan: planDown > 0 || planUp > 0
    readonly property bool hasReference: backend.refTs > 0
    readonly property real yMax: Math.max(peak, backend.refDownload, backend.refUpload, planDown, planUp, 1) * 1.08

    // Das Canvas zeichnet nicht von selbst neu, wenn das Thema wechselt.
    readonly property string paintColors: [Theme.down, Theme.up, Theme.border].join()

    onPaintColorsChanged: canvas.requestPaint()
    onYMaxChanged: canvas.requestPaint()

    Connections {
        target: root.backend
        function onSample(upload: bool, fraction: real, mbps: real) {
            (upload ? root.upPoints : root.downPoints).push(Qt.point(fraction, mbps));
            root.peak = Math.max(root.peak, mbps);
            canvas.requestPaint();
        }
        function onGraphReset() {
            root.downPoints = [];
            root.upPoints = [];
            root.peak = 0;
            canvas.requestPaint();
        }
        function onReferenceChanged() {
            canvas.requestPaint();
        }
    }

    Canvas {
        id: canvas
        anchors.fill: parent
        anchors.margins: 1
        anchors.topMargin: 24

        function yOf(value) {
            return height - 4 - value / root.yMax * (height - 8);
        }

        function drawLevel(ctx, value, color, dash, alpha) {
            if (value <= 0)
                return;
            const y = Math.round(yOf(value)) + 0.5;
            ctx.beginPath();
            ctx.setLineDash(dash);
            ctx.strokeStyle = Qt.alpha(color, alpha);
            ctx.lineWidth = 1;
            ctx.lineCap = "round";
            ctx.moveTo(10, y);
            ctx.lineTo(width - 10, y);
            ctx.stroke();
            ctx.setLineDash([]);
        }

        function drawSeries(ctx, points, color) {
            if (points.length < 2)
                return;
            const px = p => p.x * width;
            const py = p => yOf(p.y);
            const trace = () => {
                ctx.moveTo(px(points[0]), py(points[0]));
                for (let i = 1; i < points.length - 1; ++i) {
                    const a = points[i], b = points[i + 1];
                    ctx.quadraticCurveTo(px(a), py(a), (px(a) + px(b)) / 2, (py(a) + py(b)) / 2);
                }
                const last = points[points.length - 1];
                ctx.lineTo(px(last), py(last));
            };

            const fill = ctx.createLinearGradient(0, 0, 0, height);
            fill.addColorStop(0, Qt.alpha(color, 0.26));
            fill.addColorStop(1, Qt.alpha(color, 0));
            ctx.beginPath();
            trace();
            ctx.lineTo(px(points[points.length - 1]), height);
            ctx.lineTo(px(points[0]), height);
            ctx.closePath();
            ctx.fillStyle = fill;
            ctx.fill();

            ctx.beginPath();
            trace();
            ctx.strokeStyle = color;
            ctx.lineWidth = 2;
            ctx.lineJoin = "round";
            ctx.stroke();

            // Leuchtender Punkt am aktuellen Ende, wie im Verlauf von Flusel.
            const end = points[points.length - 1];
            const x = Math.min(px(end), width - 7);
            for (const [radius, alpha] of [[7, 0.18], [3, 1]]) {
                ctx.beginPath();
                ctx.arc(x, py(end), radius, 0, 2 * Math.PI);
                ctx.fillStyle = Qt.alpha(color, alpha);
                ctx.fill();
            }
        }

        onPaint: {
            const ctx = getContext("2d");
            ctx.reset();
            ctx.strokeStyle = Theme.border;
            ctx.lineWidth = 1;
            ctx.beginPath();
            for (let i = 1; i < 3; ++i) {
                const y = Math.round(height * i / 3) + 0.5;
                ctx.moveTo(10, y);
                ctx.lineTo(width - 10, y);
            }
            ctx.stroke();
            drawLevel(ctx, root.planDown, Theme.down, [5, 4], 0.4);
            drawLevel(ctx, root.planUp, Theme.up, [5, 4], 0.4);
            if (root.hasReference) {
                drawLevel(ctx, root.backend.refDownload, Theme.down, [1, 3.5], 0.85);
                drawLevel(ctx, root.backend.refUpload, Theme.up, [1, 3.5], 0.85);
            }
            drawSeries(ctx, root.downPoints, Theme.down);
            drawSeries(ctx, root.upPoints, Theme.up);
        }
    }

    Row {
        x: 12
        y: 8
        spacing: 12
        Text {
            text: qsTr("↓ Download")
            color: Theme.down
            font.pixelSize: 10
        }
        Text {
            text: qsTr("↑ Upload")
            color: Theme.up
            font.pixelSize: 10
        }
    }

    Row {
        anchors.right: parent.right
        anchors.rightMargin: 12
        y: 8
        spacing: 10
        Text {
            visible: root.hasReference
            text: qsTr("··· Ref. %1").arg(root.backend.refLabel)
            color: Theme.muted
            font.pixelSize: 10
        }
        Text {
            visible: root.hasPlan
            text: qsTr("- - Tarif")
            color: Theme.muted
            font.pixelSize: 10
        }
        Text {
            visible: root.peak > 0
            text: qsTr("max %1 %2").arg(Theme.format(root.peak * root.backend.unitFactor)).arg(root.backend.unit)
            color: Theme.muted
            font.features: { "tnum": 1 }
            font.pixelSize: 10
        }
    }
}
