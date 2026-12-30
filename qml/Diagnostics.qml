import QtQuick 2.0

Rectangle {
    id: page
    property Item dataSource
    property int sheet: 0
    property string stamp
    property string sourceLabel
    property var sheets: []
    property string missing: "Unavailable"
    signal back()
    color: "#0d1721"
    clip: true

    function code(value) { return value < 0 ? missing : value.toString() }

    function configRows() {
        var d = dataSource
        return ["Vehicle codes",
                ["Configuration", d.configState === 1 ? "Reading..." :
                    d.configState === 2 ? "Read complete" : d.configState === -2 ? "Timed out" : missing],
                ["Model", code(d.modelCode)],
                ["Engine", code(d.engineCode)],
                ["Propulsion type", code(d.propulsionCode)],
                ["Gearbox", code(d.gearboxCode)],
                ["IHU equipment level", code(d.levelCode)]]
    }

    // The isolated one-time configuration lookup may finish after the snapshot.
    property int configState: dataSource.configState
    onConfigStateChanged: {
        if (sheets.length && configState !== 1)
            sheets = sheets.slice(0, 4).concat([configRows()])
    }

    function capture() {
        var d = dataSource
        d.diagnosticsAsked()
        var pack = d.connected && d.packMv > 0
        var status = d.feedReady === -2 ? "Timer unavailable" :
                     d.feedReady === 0 ? "Input unavailable" :
                     d.connected ? "Receiving" :
                     d.sampleAge < 0 ? "No vehicle data" :
                     d.sampleAge >= 3 ? "Stale input" : "Waiting for valid data"
        sourceLabel = d.demo ? "DEMO" : d.feedReady === -1 ? "PREVIEW" : "SENSUS"
        stamp = Qt.formatTime(new Date(), "hh:mm:ss")
        sheets = [
            ["Powertrain",
             ["Vehicle speed", d.connected ? (d.speedMilli / 1000).toFixed(1) + " km/h" : missing],
             ["Petrol flow", d.connected ? (d.fuelRate / 1000).toFixed(3) + " L/h" : missing],
             ["HV battery power", d.connected ? (d.batteryWatts / 1000).toFixed(3) + " kW" : missing],
             ["HV pack voltage", pack ? (d.packMv / 1000).toFixed(2) + " V" : missing],
             ["HV pack current", pack ? (d.packMa / 1000).toFixed(3) + " A" : missing],
             ["Discharge polarity", pack ? (d.polarity === 1 ? "Positive current" : "Negative current") : missing]],
            ["Input & display",
             ["Telemetry status", status],
             ["Last input", d.sampleAge < 0 ? missing : d.sampleAge + " s ago"],
             ["Power source", !d.connected ? missing : pack ? "Voltage and current" : "Direct watts"],
             ["Usable pixels", width + " x " + height + " at " + x + ", " + y],
             ["HMI state / banner", d.layoutState + " / " + d.banner + " px"],
             ["Trip storage", d.storageError ? "Not saved" : d.feedReady === -1 && !d.demo ? "Off" : "Ready"]],
            ["Head unit",
             ["Graphics / IHU estimate", d.feedReady === -1 ? "Desktop preview" :
                 d.gpuType === 1 ? "SGX / 3.0" : d.gpuType === 2 ? "RGX / 3.1 or 3.2" : missing],
             ["Windows CE", d.osMajor ? d.osMajor + "." + d.osMinor + " build " + d.osBuild : missing],
             ["CPU cores", d.cpuCores || missing],
             ["RAM free / total", d.ramTotal ? d.ramFree + " / " + d.ramTotal + " MiB" : missing],
             ["Storage available", d.diskFree < 0 ? missing : d.diskFree + " MiB"],
             ["Unit uptime", d.uptimeSeconds < 0 ? missing : d.uptimeSeconds + " s"]],
            [d.tripIndex ? "Previous trip " + d.tripIndex : "Current trip",
             ["Total distance", d.available ? d.metres + " m" : missing],
             ["Petrol distance", d.available ? d.petrolMetres + " m" : missing],
             ["Electric distance", d.available ? d.electricMetres + " m" : missing],
             ["Petrol used", d.available ? d.millilitres + " mL" : missing],
             ["Battery out / in", d.available ? d.outWh + " / " + d.inWh + " Wh" : missing],
             ["Saved trips", d.historySize + " / 5"]],
            configRows()
        ]
    }

    Text {
        x: 20; y: 13; font.pixelSize: 24; font.bold: true; color: "#edf4fb"
        text: sheets.length ? (sheet + 1) + "/" + sheets.length + "   " + sheets[sheet][0] : ""
    }
    Text {
        anchors.right: parent.right; anchors.rightMargin: 20; y: 16
        color: "#65e3cb"; font.pixelSize: 19
        text: sourceLabel + "   Snapshot " + stamp
    }
    Column {
        x: 16; y: 56; width: parent.width - 32
        Repeater {
            model: 6
            Rectangle {
                property var row: page.sheets.length ? page.sheets[page.sheet][index + 1] : ["", ""]
                width: page.width - 32; height: Math.min(65, Math.floor((page.height - 134) / 6))
                color: index % 2 ? "#101e29" : "#192936"
                Text {
                    x: 12; anchors.verticalCenter: parent.verticalCenter
                    text: parent.row[0]; color: "#cadbe9"; font.pixelSize: 21
                }
                Text {
                    anchors.right: parent.right; anchors.rightMargin: 12
                    anchors.verticalCenter: parent.verticalCenter
                    text: parent.row[1]; font.pixelSize: 22; font.bold: true
                    color: text === page.missing ? "#ffc17a" : "#f5f9fd"
                }
            }
        }
    }
    Row {
        x: 16; anchors.bottom: parent.bottom; anchors.bottomMargin: 10; spacing: 12
        Action {
            objectName: "diagnosticsBack"; width: (page.width - 68) / 4
            label: "Back"
            onClicked: { page.sheet = 0; page.back() }
        }
        Action {
            objectName: "diagnosticsRefresh"; width: (page.width - 68) / 4
            label: "Refresh"; onClicked: page.capture()
        }
        Action {
            objectName: "diagnosticsPrev"; width: (page.width - 68) / 4
            label: "Previous"; enabled: page.sheet > 0; onClicked: page.sheet--
        }
        Action {
            objectName: "diagnosticsNext"; width: (page.width - 68) / 4
            label: "Next"; enabled: page.sheet + 1 < page.sheets.length; onClicked: page.sheet++
        }
    }
}
