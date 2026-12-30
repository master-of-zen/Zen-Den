import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#0b161c"

    // KSplash sets stage as the session starts. Never delay the handoff.
    property int stage: 0
    readonly property int motion: Kirigami.Units.longDuration > 1 ? Kirigami.Units.longDuration : 0
    readonly property real unit: Math.max(0.65, Math.min(1.55, Math.min(width / 850, height / 810)))
    readonly property bool ready: stage >= 5

    Image {
        anchors.fill: parent
        source: "Spirit.png"
        fillMode: Image.PreserveAspectCrop
        mipmap: true
    }

    Rectangle {
        anchors.fill: parent
        color: "#07141c"
        opacity: root.ready ? 0.12 : 0.49
        Behavior on opacity {
            NumberAnimation { duration: root.motion * 2; easing.type: Easing.InOutSine }
        }
    }

    Column {
        id: logo
        anchors.centerIn: parent
        anchors.verticalCenterOffset: root.unit * 18
        spacing: 5 * root.unit
        opacity: root.ready ? 0 : 1
        Behavior on opacity {
            NumberAnimation { duration: root.motion; easing.type: Easing.InOutSine }
        }

        Image {
            id: sun
            anchors.horizontalCenter: parent.horizontalCenter
            width: Math.round(110 * root.unit)
            height: width
            sourceSize: Qt.size(width * 2, height * 2)
            source: "sunrise.svg"
            transform: Translate {
                id: rise
                y: 0
            }
            Component.onCompleted: {
                if (root.motion > 0)
                    dawn.start()
            }
            ParallelAnimation {
                id: dawn
                NumberAnimation {
                    target: rise
                    property: "y"
                    from: 12 * root.unit
                    to: 0
                    duration: root.motion * 3
                    easing.type: Easing.OutCubic
                }
                NumberAnimation {
                    target: sun
                    property: "opacity"
                    from: 0.25
                    to: 1
                    duration: root.motion * 2
                }
            }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.horizontalCenterOffset: font.letterSpacing / 2
            text: "SPIRIT"
            font.family: "Iosevka Charon"
            font.pixelSize: Math.round(34 * root.unit)
            font.letterSpacing: 8 * root.unit
            color: "#f4f1e8"
            style: Text.Raised
            styleColor: "#800b161c"
        }

        Item { width: 1; height: 12 * root.unit }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 11 * root.unit
            Repeater {
                model: 5
                Rectangle {
                    required property int index
                    width: Math.round(6 * root.unit)
                    height: width
                    radius: width / 2
                    color: index <= root.stage ? "#f2c14e" : "#76f4f1e8"
                    Behavior on color {
                        ColorAnimation { duration: root.motion }
                    }
                }
            }
        }
    }
}
