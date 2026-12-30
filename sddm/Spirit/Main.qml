import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator

Rectangle {
    id: root
    width: 1440
    height: 810
    color: ink

    readonly property color ink: "#0b161c"
    readonly property color cream: "#f4f1e8"
    readonly property color gold: "#f2c14e"
    readonly property int controlRadius: 4
    readonly property int menuRadius: 6
    readonly property int surfaceRadius: 8
    readonly property string face: config.font || "Sans Serif"
    readonly property bool compact: height < 620
    property date now: new Date()
    property string message: ""
    property bool waiting: false

    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: root.now = new Date()
    }

    KeyboardIndicator.KeyState {
        id: caps
        key: Qt.Key_CapsLock
    }

    function login() {
        if (waiting)
            return;
        if (!user.text.trim()) {
            user.forceActiveFocus();
            return;
        }
        if (session.currentIndex < 0) {
            message = qsTr("No desktop session available");
            return;
        }
        message = "";
        submit.forceActiveFocus();
        waiting = true;
        sddm.login(user.text.trim(), password.text, session.currentIndex);
        password.clear();
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.waiting = false;
            root.message = qsTr("Sign-in failed. Try again.");
            password.forceActiveFocus();
        }
        function onLoginSucceeded() {
            root.message = "";
            root.waiting = true;
        }
    }

    Image {
        anchors.fill: parent
        source: config.background || "Spirit.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
        mipmap: true
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop {
                position: 0
                color: "#380b161c"
            }
            GradientStop {
                position: 0.6
                color: "#090b161c"
            }
            GradientStop {
                position: 1
                color: "#c80b161c"
            }
        }
    }

    component Caption: Text {
        font.family: root.face
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        color: root.cream
        elide: Text.ElideRight
    }
    component Choice: C.ComboBox {
        id: choice
        font.family: root.face
        font.pixelSize: 16
        padding: 9
        palette.text: root.cream
        palette.buttonText: root.cream
        palette.windowText: root.cream
        palette.base: root.ink
        palette.window: root.ink
        palette.button: root.ink
        palette.dark: root.cream
        palette.highlight: "#49402b"
        palette.highlightedText: root.gold
        palette.mid: "#47585c"
        popup.padding: 3
        popup.background: Rectangle {
            radius: root.menuRadius
            color: root.ink
            border.color: "#47585c"
        }
        delegate: C.ItemDelegate {
            id: entry
            required property int index
            width: ListView.view.width
            height: 44
            highlighted: choice.highlightedIndex === index
            contentItem: Caption {
                text: choice.textAt(entry.index)
                horizontalAlignment: Text.AlignLeft
                color: entry.highlighted ? root.gold : root.cream
                font.pixelSize: 16
            }
            background: Rectangle {
                color: entry.highlighted ? "#49402b" : root.ink
                radius: root.controlRadius
            }
        }
        background: Rectangle {
            color: "#c70b161c"
            radius: root.controlRadius
            border.color: choice.hovered || choice.activeFocus ? root.gold : "transparent"
        }
    }
    component Action: C.Button {
        id: action
        implicitHeight: 40
        implicitWidth: Math.max(46, label.implicitWidth + 24)
        contentItem: Caption {
            id: label
            text: action.text
            color: action.down || action.hovered || action.activeFocus ? root.gold : root.cream
            font.pixelSize: 16
        }
        background: Rectangle {
            color: action.down ? "#49402b" : action.hovered || action.activeFocus ? "#ee19282d" : "#c70b161c"
            radius: root.controlRadius
            border.color: action.visualFocus ? root.gold : "transparent"
        }
    }
    component Field: C.TextField {
        id: field
        color: root.cream
        placeholderTextColor: "#c8d0cb"
        font.family: root.face
        font.pixelSize: 19
        leftPadding: 12
        rightPadding: 46
        selectionColor: "#49402b"
        selectedTextColor: root.gold
        background: Rectangle {
            color: "#800b161c"
            radius: root.controlRadius
            Rectangle {
                anchors.bottom: parent.bottom
                anchors.horizontalCenter: parent.horizontalCenter
                width: parent.width - root.controlRadius
                height: field.activeFocus ? 2 : 1
                radius: height / 2
                color: field.activeFocus ? root.gold : "#738584"
            }
        }
    }

    Column {
        width: parent.width - 20
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.max(0, (panel.y - height) / 2)
        visible: panel.y > height + 4
        Caption {
            width: parent.width
            font.pixelSize: Math.min(122, Math.round(root.height * 0.133))
            font.weight: Font.Light
            text: Qt.formatTime(root.now, Qt.locale().timeFormat(Locale.ShortFormat))
            style: Text.Raised
            styleColor: "#a00b161c"
        }
        Caption {
            width: parent.width
            font.pixelSize: Math.min(32, Math.round(root.height * 0.034))
            text: root.now.toLocaleDateString(Qt.locale(), "dddd, d MMMM yyyy")
            style: Text.Raised
            styleColor: "#a00b161c"
        }
    }

    Rectangle {
        id: panel
        width: Math.min(root.width - 32, 366)
        height: root.compact ? 178 : 236
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.max(4, Math.min(footer.y - height - 12, Math.round(root.height * 0.56 - height / 2)))
        radius: root.surfaceRadius
        color: "#dc0b161c"
        border.color: "#2ac8d0cb"
        Image {
            visible: !root.compact
            source: "sunrise.svg"
            width: 46
            height: 46
            y: 16
            anchors.horizontalCenter: parent.horizontalCenter
            sourceSize: Qt.size(92, 92)
        }
        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width - 52
            y: root.compact ? 18 : 75
            spacing: 12
            enabled: !root.waiting
            Item {
                width: parent.width
                height: 46
                Field {
                    id: user
                    anchors.fill: parent
                    placeholderText: qsTr("Username")
                    Accessible.name: placeholderText
                    inputMethodHints: Qt.ImhNoAutoUppercase | Qt.ImhNoPredictiveText
                    onAccepted: password.forceActiveFocus()
                    onTextChanged: {
                        password.clear();
                        root.message = "";
                    }
                }
                Choice {
                    id: users
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: 42
                    height: 42
                    model: userModel
                    textRole: "name"
                    displayText: ""
                    visible: count > 0
                    Accessible.name: qsTr("Choose user")
                    popup.width: parent.width
                    popup.x: width - popup.width
                    background: Rectangle {
                        color: users.hovered || users.activeFocus ? "#49402b" : "transparent"
                        radius: root.controlRadius
                    }
                    onActivated: {
                        user.text = currentText;
                        password.forceActiveFocus();
                    }
                }
            }
            Item {
                width: parent.width
                height: 46
                Field {
                    id: password
                    anchors.fill: parent
                    echoMode: TextInput.Password
                    passwordMaskDelay: 0
                    placeholderText: qsTr("Password")
                    Accessible.name: placeholderText
                    onAccepted: root.login()
                    onTextEdited: root.message = ""
                    Keys.onEscapePressed: clear()
                }
                Action {
                    id: submit
                    anchors.right: parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    width: 42
                    height: 40
                    Accessible.name: qsTr("Sign in")
                    contentItem: Caption {
                        font.pixelSize: 26
                        text: "→"
                        color: submit.hovered || submit.activeFocus ? root.ink : root.gold
                    }
                    background: Rectangle {
                        radius: root.controlRadius
                        color: submit.hovered || submit.activeFocus ? root.gold : "transparent"
                    }
                    onClicked: root.login()
                }
            }
        }
        Caption {
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            height: 48
            width: parent.width - 16
            font.pixelSize: 16
            color: root.message ? "#ffac9f" : root.gold
            text: root.waiting ? qsTr("Signing in…") : root.message || (caps.locked ? qsTr("Caps Lock is on") : "")
        }
    }

    RowLayout {
        id: footer
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: root.width > 680 ? 24 : 8
        spacing: 8
        enabled: !root.waiting
        Choice {
            id: session
            Layout.preferredWidth: Math.min(230, root.width * 0.35)
            model: sessionModel
            textRole: "name"
            Accessible.name: qsTr("Desktop session")
            Component.onCompleted: currentIndex = count ? Math.max(0, Math.min(sessionModel.lastIndex, count - 1)) : -1
        }
        Choice {
            id: layouts
            Layout.preferredWidth: Math.min(190, root.width * 0.3)
            model: keyboard.layouts
            textRole: "longName"
            visible: count > 1
            currentIndex: keyboard.currentLayout
            Accessible.name: qsTr("Keyboard layout")
            onActivated: keyboard.currentLayout = currentIndex
        }
        Item {
            Layout.fillWidth: true
        }
        Action {
            id: power
            text: qsTr("Power")
            visible: sddm.canSuspend || sddm.canReboot || sddm.canPowerOff || sddm.canHibernate
            onClicked: menu.open()
            C.Popup {
                id: menu
                x: power.width - width
                y: -height - 8
                padding: 6
                focus: true
                background: Rectangle {
                    color: root.ink
                    radius: root.menuRadius
                    border.color: "#445459"
                }
                contentItem: Column {
                    spacing: 3
                    Action {
                        width: 155
                        visible: sddm.canSuspend
                        text: qsTr("Sleep")
                        onClicked: {
                            menu.close();
                            sddm.suspend();
                        }
                    }
                    Action {
                        width: 155
                        visible: sddm.canHibernate
                        text: qsTr("Hibernate")
                        onClicked: {
                            menu.close();
                            sddm.hibernate();
                        }
                    }
                    Action {
                        width: 155
                        visible: sddm.canReboot
                        text: qsTr("Restart")
                        onClicked: {
                            menu.close();
                            sddm.reboot();
                        }
                    }
                    Action {
                        width: 155
                        visible: sddm.canPowerOff
                        text: qsTr("Shut down")
                        onClicked: {
                            menu.close();
                            sddm.powerOff();
                        }
                    }
                }
            }
        }
    }
    Component.onCompleted: {
        users.currentIndex = userModel.lastIndex >= 0 ? userModel.lastIndex : (users.count ? 0 : -1);
        user.text = userModel.lastUser || users.currentText;
        if (user.text)
            password.forceActiveFocus();
        else
            user.forceActiveFocus();
    }
}
