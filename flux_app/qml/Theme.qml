pragma Singleton
import QtQuick

// Wie in Flusel und TaskDeck: hell oder dunkel, dazu ein Farbthema.
// »Aurora« im Dunkeln ist die ursprüngliche Farbwelt von Flux.
QtObject {
    property string appearance: "dark"  // "system", "light" oder "dark"
    property string scheme: "aurora"
    property string desktopAccent: ""   // "#rrggbb", leer wenn der Desktop keine Farbe nennt

    readonly property bool dark: appearance === "dark"
        || (appearance === "system" && Qt.styleHints.colorScheme !== Qt.ColorScheme.Light)
    readonly property bool aurora: scheme === "aurora" || (scheme === "desktop" && desktopAccent === "")

    // Flächen: blaustichiges Schiefergrau oder dieselbe Welt in hell, Linien bläulich statt grau.
    readonly property color chrome: dark ? "#0b0f1c" : "#e7ecf6"
    readonly property color bg: dark ? "#101524" : "#f3f6fc"
    readonly property color surface: dark ? "#161c2e" : "#ffffff"
    readonly property color surfaceTop: dark ? "#1d2540" : "#ffffff"
    readonly property color popover: dark ? "#1b2238" : "#ffffff"
    readonly property color control: dark ? "#1c243b" : "#ffffff"
    readonly property color controlHover: dark ? "#212a44" : "#d5deef"
    readonly property color track: dark ? "#242c44" : "#e0e6f2"
    readonly property color border: dark ? Qt.rgba(0.663, 0.741, 1, 0.11) : Qt.rgba(0.106, 0.165, 0.333, 0.13)
    readonly property color borderStrong: dark ? Qt.rgba(0.663, 0.741, 1, 0.2) : Qt.rgba(0.106, 0.165, 0.333, 0.24)
    readonly property color overlay: dark ? "#b0050812" : "#701b2a55"
    readonly property color text: dark ? "#ecf0fa" : "#141b2e"
    readonly property color muted: dark ? "#9aa6c0" : "#55617c"
    readonly property color success: dark ? "#4fd69a" : "#0e7f4d"
    readonly property color error: dark ? "#ff7d74" : "#c2352d"
    readonly property color warn: dark ? "#f2b84b" : "#8f5b00"

    // Die zwei Farben des Themas: Download und Upload.
    readonly property var tones: pair(scheme, dark)
    readonly property color down: tones[0]
    readonly property color up: tones[1]
    readonly property color primary: aurora ? (dark ? "#4c9bf5" : "#1f6fd6") : down
    // Verlauf der Hauptaktion, dunkel genug für weiße Schrift.
    readonly property color actionFrom: aurora ? "#0f7c93" : readable(pair(scheme, false)[0], "white", "black")
    readonly property color actionTo: aurora ? "#2a56d8" : readable(pair(scheme, false)[1], "white", "black")
    // Umgebungslicht des Fensters und Fluxis Körper leuchten in beiden Fassungen.
    readonly property var glow: aurora ? ["#1a97ab", "#365fdb", "#6a45d8"] : lights(pair(scheme, true))
    readonly property real glowStrength: dark ? 1 : 0.6
    readonly property var mascot: aurora ? ["#7ff5d6", "#2cc4de", "#8f7dff"] : droplet(pair(scheme, true))

    readonly property int radius: 8
    readonly property int radiusCard: 14

    function pair(name: string, onDark: bool): var {
        const table = {
            aurora: onDark ? ["#22b8d6", "#9a8cff"] : ["#0a7489", "#6248d6"],
            ocean: onDark ? ["#22c3d6", "#4c8dff"] : ["#0a7489", "#1a5fd0"],
            forest: onDark ? ["#3ecf8e", "#a8e05f"] : ["#0f7b4a", "#4d7c0f"],
            amber: onDark ? ["#f5a524", "#ff6b5a"] : ["#8f5600", "#b3431f"],
            rose: onDark ? ["#ff6fae", "#b37dff"] : ["#b8235f", "#7a3fc0"]
        };
        if (name !== "desktop" || desktopAccent === "")
            return table[name] ?? table.aurora;
        // Die Desktopfarbe kann alles sein: lesbar machen, Gegenpol wie bei Aurora.
        const base = Qt.color(desktopAccent);
        const violet = base.hslSaturation > 0.15 && Math.abs(base.hslHue - 0.69) < 0.12;
        const accent = readable(base, onDark ? "#1b2238" : "#f3f6fc", onDark ? "white" : "black");
        return [accent, table.aurora[violet ? 0 : 1]];
    }

    function lights(tones: var): var {
        const middle = mix(tones[0], tones[1], 0.5);
        return [Qt.darker(tones[0], 1.35), Qt.darker(middle, 1.35), Qt.darker(tones[1], 1.35)];
    }

    function droplet(tones: var): var {
        return [Qt.lighter(tones[0], 1.35), Qt.color(tones[0]), Qt.color(tones[1])];
    }

    function mix(from: color, to: color, share: real): color {
        return Qt.rgba(from.r + (to.r - from.r) * share, from.g + (to.g - from.g) * share,
                       from.b + (to.b - from.b) * share, 1);
    }

    // Kontrastverhältnis nach WCAG, zwischen 1 und 21.
    function contrast(one: color, two: color): real {
        const linear = v => v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
        const light = c => 0.2126 * linear(c.r) + 0.7152 * linear(c.g) + 0.0722 * linear(c.b);
        const a = light(one), b = light(two);
        return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    }

    // Rückt die Farbe so weit Richtung `toward`, bis sie sich von `surface` abhebt.
    function readable(tone: color, surface: color, toward: color): color {
        for (let step = 0; step <= 20; ++step) {
            const candidate = mix(tone, toward, step / 20);
            if (contrast(candidate, surface) >= 4.7)
                return candidate;
        }
        return toward;
    }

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
            return dark ? "#b5d66b" : "#4d7c0f";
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
