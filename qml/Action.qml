import QtQuick 2.0

Rectangle {
    property string label
    signal clicked()
    width: 204; height: 60; radius: 12
    color: touch.pressed ? "#3f6077" : "#243e51"
    opacity: enabled ? 1 : 0.45
    Text {
        anchors.centerIn: parent
        text: parent.label
        color: "#edf4fb"; font.pixelSize: 20
    }
    MouseArea {
        id: touch
        anchors.fill: parent
        onClicked: parent.clicked()
    }
}
