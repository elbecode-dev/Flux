import QtQuick
import QtQuick.Shapes

// Fluxi, ein Tropfen mit wehender Spitze – dieselbe Form wie im App-Icon (icon.svg).
// Fluxi hält still und hüpft nur, wenn sich die Laune ändert.
Item {
    id: root

    property string mood: "calm"  // "calm", "busy" oder "happy"

    implicitWidth: 24
    implicitHeight: 24
    Accessible.ignored: true
    onMoodChanged: hop.restart()

    function oval(x: real, y: real, rx: real, ry: real): string {
        return "M" + (x - rx) + "," + y + " a" + rx + "," + ry + " 0 1 0 " + 2 * rx + ",0"
             + " a" + rx + "," + ry + " 0 1 0 " + -2 * rx + ",0 Z";
    }

    Item {
        id: figure
        width: root.width
        height: root.height

        // Zeichenfläche 96 × 96; links bleibt Platz für die Fahrtwind-Striche.
        Shape {
            x: -4 * scale
            y: -4 * scale
            width: 96
            height: 96
            scale: root.height / 96
            transformOrigin: Item.TopLeft
            preferredRendererType: Shape.CurveRenderer

            ShapePath {
                strokeWidth: -1
                fillGradient: LinearGradient {
                    x1: 29
                    y1: 12
                    x2: 78
                    y2: 92
                    GradientStop { position: 0; color: Theme.mascot[0] }
                    GradientStop { position: 0.5; color: Theme.mascot[1] }
                    GradientStop { position: 1; color: Theme.mascot[2] }
                }
                PathSvg {
                    path: "M22 12 C44 6 68 15 79 34 C86 44 89 52 89 61 C89 79 73 92 53 92"
                        + " C33 92 18 79 18 62 C18 50 25 41 33 35 C40 29 39 21 22 12 Z"
                }
            }
            ShapePath {
                strokeColor: "#8cffffff"
                strokeWidth: 5
                fillColor: "transparent"
                capStyle: ShapePath.RoundCap
                PathSvg { path: "M29 58 C30 49 36 43 43 39" }
            }
            ShapePath {
                strokeWidth: -1
                fillColor: "#101524"
                PathSvg {
                    path: root.mood === "happy" ? "M49 71 Q57 86 65 71 Z"
                        : root.oval(45, 59, 6.5, 8.5) + root.oval(69, 59, 6.5, 8.5)
                          + (root.mood === "busy" ? root.oval(57, 76, 4, 4.5) : "")
                }
            }
            ShapePath {
                strokeWidth: -1
                fillColor: "white"
                PathSvg {
                    path: root.mood === "happy" ? ""
                        : root.oval(47.4, 55.6, 2.6, 2.6) + root.oval(71.4, 55.6, 2.6, 2.6)
                }
            }
            ShapePath {
                strokeColor: "#101524"
                strokeWidth: 3.6
                fillColor: "transparent"
                capStyle: ShapePath.RoundCap
                PathSvg {
                    path: root.mood === "happy" ? "M38 62 Q45 51 52 62 M62 62 Q69 51 76 62"
                        : root.mood === "busy" ? "" : "M51 73 Q57 79 63 73"
                }
            }
            ShapePath {
                strokeColor: root.mood === "busy" ? Theme.down : "transparent"
                strokeWidth: 5
                fillColor: "transparent"
                capStyle: ShapePath.RoundCap
                PathSvg { path: "M7 62 H13" }
            }
            ShapePath {
                strokeColor: root.mood === "busy" ? Theme.up : "transparent"
                strokeWidth: 5
                fillColor: "transparent"
                capStyle: ShapePath.RoundCap
                PathSvg { path: "M9 77 H17" }
            }
        }
    }

    SequentialAnimation {
        id: hop
        NumberAnimation { target: figure; property: "y"; to: -root.height * 0.18; duration: 130; easing.type: Easing.OutQuad }
        NumberAnimation { target: figure; property: "y"; to: 0; duration: 210; easing.type: Easing.InQuad }
    }
}
