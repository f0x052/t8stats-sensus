import QtQuick 2.0

Item {
    id: plane
    width: 768; height: 1024
    property int safeX: 0
    property int safeY: 0
    property int safeWidth: 768
    property int safeHeight: 1024
    property int touchY: 0
    property int layoutState: 4
    property int banner: layoutState === 3 && touchY > safeY &&
                         touchY < safeY + safeHeight - 100 ? touchY - safeY : 0
    property bool demo: false
    property int connected: 0
    property int storageError: 0
    property int tripIndex: 0
    property int historySize: 0
    property int hasTrip: 0
    property int metres: 0
    property int petrolMetres: 0
    property int electricMetres: 0
    property int millilitres: 0
    property int outWh: 0
    property int inWh: 0
    property int fuelAverage: -1
    property int electricAverage: -1
    property int fuelRate: 0
    property int batteryWatts: 0
    property bool expanded: layoutState === 4
    property bool confirming: false
    property bool available: hasTrip || connected
    property bool diagnosticsOpen: false
    property int speedMilli: 0
    property int packMv: 0
    property int packMa: 0
    property int polarity: 0
    property int feedReady: -1
    property int sampleAge: -1
    property int uptimeSeconds: -1
    property int cpuCores: 0
    property int ramTotal: 0
    property int ramFree: 0
    property int diskFree: -1
    property int osMajor: 0
    property int osMinor: 0
    property int osBuild: 0
    property int gpuType: 0
    property int configState: 0
    property int modelCode: -1
    property int engineCode: -1
    property int propulsionCode: -1
    property int gearboxCode: -1
    property int levelCode: -1
    signal diagnosticsAsked()
    signal archiveAsked()
    signal browseAsked()
    onLayoutStateChanged: confirming = false

    function amount(value, digits) {
        return available ? (value / 1000).toFixed(digits) : "--"
    }

    Rectangle {
        id: panel
        objectName: "appPanel"
        visible: !diagnosticsOpen
        x: plane.safeX; y: plane.safeY + plane.banner
        width: plane.safeWidth; height: plane.safeHeight - plane.banner
        color: "#0d1721"
        clip: true

        Text {
            x: 24; y: 20
            text: tripIndex ? "Previous trip " + tripIndex : "Current trip"
            color: "#edf4fb"; font.pixelSize: 25; font.bold: true
        }
        Text {
            x: 238; y: 22
            text: amount(metres, 1) + " km"
            color: "#c5d3e0"; font.pixelSize: 23
        }
        Text {
            anchors.right: parent.right; anchors.rightMargin: 24; y: 25
            text: (demo ? "DEMO" : connected ? "LIVE" : "No vehicle data") +
                  (storageError ? "  /  Not saved" : "")
            color: storageError || !connected ? "#ffbe78" : "#9db7cc"; font.pixelSize: 18
        }

        Row {
            x: 24; y: 70; spacing: 14
            Repeater {
                model: 2
                Rectangle {
                    property bool electric: index === 1
                    property color accent: electric ? "#65e3cb" : "#ffc17a"
                    property int average: electric ? electricAverage : fuelAverage
                    property int distance: electric ? electricMetres : petrolMetres
                    width: (panel.width - 62) / 2; height: 214
                    color: "#192936"; radius: 14
                    Text {
                        x: 19; y: 15
                        text: electric ? "ELECTRIC" : "PETROL"
                        color: accent; font.pixelSize: 17; font.bold: true; font.letterSpacing: 2
                    }
                    Row {
                        x: 17; y: 44; spacing: 9
                        Text {
                            id: averageText
                            text: average < 0 ? "--" : (average / 10).toFixed(1)
                            color: "#f5f9fd"; font.pixelSize: text.length > 5 ? 29 : 47
                            font.bold: true
                        }
                        Text {
                            anchors.baseline: averageText.baseline
                            text: electric ? "kWh/100 km" : "L/100 km"
                            color: "#b0c5d7"; font.pixelSize: 18
                        }
                    }
                    Text {
                        x: 19; y: 115
                        text: amount(electric ? outWh : millilitres, 2) + (electric ? " kWh used" : " L used")
                        color: "#e0ebf4"; font.pixelSize: 20
                    }
                    Rectangle {
                        x: 19; y: 156; width: parent.width - 38; height: 5; radius: 2
                        color: "#324654"
                        Rectangle {
                            width: metres ? parent.width * distance / metres : 0
                            height: 5; radius: 2; color: accent
                        }
                    }
                    Text {
                        x: 19; y: 173
                        text: amount(distance, 1) + " active km"
                        color: "#b0c5d7"; font.pixelSize: 19
                    }
                }
            }
        }
        Text {
            x: 24; y: 312; color: "#9bd5ff"; font.pixelSize: 24; font.bold: true
            text: amount(inWh, 2) + " kWh"
        }
        Text {
            x: 24; y: 344; color: "#b0c5d7"; font.pixelSize: 18
            text: "Recovered / charged energy"
        }
        Action {
            objectName: "diagnosticsButton"
            anchors.right: parent.right; anchors.rightMargin: 24; y: 311
            label: "Diagnostics"
            onClicked: {
                plane.confirming = false
                plane.diagnosticsOpen = true
                diagnostics.capture()
            }
        }
        Item {
            visible: expanded
            x: 24; y: 399; width: panel.width - 48; height: 440
            Rectangle { width: parent.width; height: 1; color: "#30424f" }
            Column {
                y: 22; spacing: 16
                Repeater {
                    model: 4
                    Item {
                        width: panel.width - 48; height: 32
                        Text {
                            text: ["Net battery use", "Incoming / used energy",
                                   "Fuel flow now", "Battery power now"][index]
                            color: "#b0c5d7"; font.pixelSize: 21
                        }
                        Text {
                            anchors.right: parent.right; color: "#edf4fb"; font.pixelSize: 22
                            text: index === 0 ? amount(outWh - inWh, 2) + " kWh" :
                                  index === 1 ? (outWh ? (100 * inWh / outWh).toFixed(1) + "%" : "--") :
                                  tripIndex || !connected ? "--" :
                                  index === 2 ? amount(fuelRate, 2) + " L/h" :
                                  amount(batteryWatts, 2) + " kW"
                        }
                    }
                }
            }
            Text {
                y: 224; width: parent.width; wrapMode: Text.WordWrap
                text: "Both sources can count the same kilometre. Battery use includes auxiliary loads. Incoming energy includes charging, not just braking."
                color: "#9db7cc"; font.pixelSize: 18
            }
            Row {
                y: 338; spacing: 16
                Action {
                    objectName: "historyButton"
                    width: (panel.width - 64) / 2
                    label: confirming ? "Cancel" : tripIndex === historySize && tripIndex ? "Current trip" : "Previous trip"
                    enabled: confirming || historySize > 0
                    onClicked: {
                        if (confirming) confirming = false
                        else plane.browseAsked()
                    }
                }
                Action {
                    objectName: "archiveButton"
                    width: (panel.width - 64) / 2
                    label: confirming ? "Confirm new trip" : "Save & start new trip"
                    enabled: !tripIndex && hasTrip && !storageError
                    onClicked: {
                        if (confirming) plane.archiveAsked()
                        confirming = !confirming
                    }
                }
            }
        }
    }
    Diagnostics {
        id: diagnostics
        objectName: "diagnosticsPage"
        anchors.fill: panel
        visible: plane.diagnosticsOpen
        dataSource: plane
        onBack: plane.diagnosticsOpen = false
    }
}
