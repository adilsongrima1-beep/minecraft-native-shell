pragma Singleton
import QtQuick
import Quickshell
Singleton {
    property var options: null
    readonly property bool dark: !!options && options.darkTheme
    readonly property color panel: dark ? "#292929" : "#c6c6c6"
    readonly property color outer: dark ? "#171717" : "#b0b0b0"
    readonly property color card: dark ? "#383838" : "#b0b0b0"
    readonly property color field: dark ? "#161616" : "#eeeeee"
    readonly property color text: dark ? "#eeeeee" : "#303030"
    readonly property color muted: dark ? "#bcbcbc" : "#454545"
    readonly property color heading: dark ? "#ffff55" : "#353535"
    readonly property color edge: dark ? "#929292" : "#202020"
    readonly property color highlight: dark ? "#919191" : "#ffffff"
    readonly property color shadow: dark ? "#141414" : "#555555"
    readonly property color button: dark ? "#535353" : "#858585"
    readonly property color hover: dark ? "#77778c" : "#9999bb"
    readonly property color selected: dark ? "#596d3f" : "#82965d"
    readonly property color buttonText: "#ffffff"
    readonly property color buttonOutline: "#292929"
    readonly property color buttonRim: dark ? "#a5a5a5" : "#dddddd"
    readonly property color buttonShadow: dark ? "#292929" : "#454545"
    readonly property color accent: dark ? "#a6d575" : "#385b1c"
    readonly property color warning: dark ? "#573232" : "#e6b3ac"
    readonly property color warningText: dark ? "#e0cda0" : "#663b25"
}
