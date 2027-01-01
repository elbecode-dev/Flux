pragma Singleton
import QtQuick

QtObject {
    // Farbwelt von Flusel: blaustichiges Schiefergrau, Linien bläulich statt weiß.
    readonly property color chrome: "#0b0f1c"
    readonly property color bg: "#101524"
    readonly property color surface: "#161c2e"
    readonly property color surfaceTop: "#1d2540"
    readonly property color popover: "#1b2238"
    readonly property color control: "#1c243b"
    readonly property color controlHover: "#212a44"
    readonly property color track: "#242c44"
    readonly property color border: Qt.rgba(0.663, 0.741, 1, 0.11)
    readonly property color borderStrong: Qt.rgba(0.663, 0.741, 1, 0.2)
    readonly property color text: "#ecf0fa"
    readonly property color muted: "#9aa6c0"
    readonly property color primary: "#4c9bf5"
    readonly property color down: "#22b8d6"
    readonly property color up: "#9a8cff"
    readonly property color success: "#4fd69a"
    readonly property color error: "#ff7d74"
    readonly property color warn: "#f2b84b"
    readonly property color actionFrom: "#0f7c93"
    readonly property color actionTo: "#2a56d8"
    readonly property int radius: 8
    readonly property int radiusCard: 14

    // Für Fremdtexte in Tooltips, die Rich-Text verstehen.
    function richSafe(text: string): string {
        return text.replace(/&/g, "&amp;").replace(/</g, "&lt;");
    }

    function format(value: real): string {
        if (value < 0)
            return "—";
        return value.toFixed(value < 10 ? 2 : value < 100 ? 1 : 0);
    }

    function gradeColor(grade: string): color {
        if (grade === "A+" || grade === "A")
            return success;
        if (grade === "B")
            return "#b5d66b";
        if (grade === "C")
            return warn;
        return error;
    }

    function duration(seconds: real): string {
        if (seconds < 90)
            return Math.max(1, Math.round(seconds)) + " s";
        const minutes = seconds / 60;
        if (minutes < 90)
            return Math.round(minutes) + " " + qsTr("Min.");
        const hours = Math.floor(seconds / 3600);
        const rest = Math.round((seconds - hours * 3600) / 60);
        return hours + " " + qsTr("Std.") + (rest > 0 ? " " + rest + " " + qsTr("Min.") : "");
    }
}
