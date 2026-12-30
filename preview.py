#!/usr/bin/env python3
"""Run the shared QML on a desktop, or check both layouts with --check."""
import argparse
from pathlib import Path
import sys

from PySide6.QtCore import QPoint, QSize, QTimer, QUrl, Qt
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtQuick import QQuickItem, QQuickView
from PySide6.QtTest import QTest
from desktop import Sample, demo_trip, snapshot, tracker, values

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--widget", dest="widget", action="store_true", help="Start in the home-screen widget (default)")
    modes.add_argument("--fullscreen", dest="widget", action="store_false", help="Start in the expanded app area")
    parser.set_defaults(widget=True)
    parser.add_argument("--check", action="store_true", help="Check QML and clicks, then exit")
    parser.add_argument("--offline", action="store_true", help="Show the disconnected vehicle state")
    args = parser.parse_args()
    app = QGuiApplication(sys.argv[:1])
    view = QQuickView()
    errors = []

    def warnings(messages):
        errors.extend(message.toString() for message in messages)
        for message in messages:
            print(message.toString(), file=sys.stderr)

    view.engine().warnings.connect(warnings)
    view.setTitle("T8StatsSensus - desktop preview")
    view.setColor(QColor("#05090d"))
    view.setResizeMode(QQuickView.ResizeMode.SizeViewToRootObject)
    view.setSource(QUrl.fromLocalFile(str(HERE / "qml" / "main.qml")))
    if view.status() == QQuickView.Status.Error or not view.rootObject():
        return 1
    root = view.rootObject()
    screen = view.screen().availableGeometry()
    unit = min(256, screen.width() // 3, (screen.height() - 60) // 4)
    size = QSize(3 * unit, 4 * unit)
    root.setTransformOrigin(QQuickItem.TransformOrigin.TopLeft)
    root.setScale(unit / 256)
    view.setMinimumSize(size)
    view.setMaximumSize(size)
    view.resize(size)

    def layout(widget):
        root.setProperty("safeX", 8 if widget else 10)
        root.setProperty("safeY", 320 if widget else 56)
        root.setProperty("safeWidth", 748)
        root.setProperty("safeHeight", 576 if widget else 856)
        root.setProperty("touchY", 499 if widget else 56)
        root.setProperty("layoutState", 3 if widget else 4)

    history = HERE / "build" / "demo-trips.bin"
    root.setProperty("demo", not args.offline)
    tick = 0
    if not args.offline:
        if not args.check and history.exists():
            data = history.read_bytes()
            if not tracker.restore(data, len(data)):
                sys.exit("Invalid demo history: " + str(history))
            tracker.sample(0, Sample(0, 60000, 4500, 9600))
        else:
            tick = demo_trip()

    def refresh():
        for key, value in values().items():
            if not root.setProperty(key, value):
                raise RuntimeError("Unknown QML property: " + key)

    def save():
        if args.check or args.offline:
            return
        try:
            temp = history.with_suffix(".tmp")
            temp.write_bytes(snapshot())
            temp.replace(history)
            root.setProperty("storageError", 0)
        except OSError as error:
            root.setProperty("storageError", 1)
            print(f"Could not save demo history: {error}", file=sys.stderr)

    def advance():
        nonlocal tick
        tick += 1000
        phases = [(60000, 4500, 9600), (45000, 0, 10500),
                  (30000, 0, -12000), (70000, 6100, 0)]
        tracker.sample(tick, Sample(tick, *phases[(tick // 10000) % len(phases)]))
        refresh()
        if tick % 30000 == 0:
            save()

    def finish():
        if tracker.archive():
            save()
            refresh()

    def browse():
        tracker.browse()
        refresh()

    root.archiveAsked.connect(finish)
    root.browseAsked.connect(browse)
    app.aboutToQuit.connect(save)
    timer = QTimer()
    timer.timeout.connect(advance)
    if not args.check and not args.offline:
        timer.start(1000)
    refresh()
    layout(args.widget)
    view.show()

    def click(name):
        button = root.findChild(QQuickItem, name)
        if not button or not button.isVisible() or not button.isEnabled():
            raise RuntimeError(f"Unavailable button: {name}")
        center = button.mapToScene(button.boundingRect().center())
        QTest.mouseClick(view, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                         QPoint(round(center.x()), round(center.y())))

    def check():
        try:
            if not QTest.qWaitForWindowExposed(view, 5000):
                raise RuntimeError("Preview window was not exposed")
            if not args.widget:
                if root.property("layoutState") != 4:
                    raise RuntimeError("Expected expanded startup")
                layout(True)
            for widget in (True, False):
                QTest.qWait(150)
                if view.size() != size or (root.width(), root.height()) != (768, 1024):
                    raise RuntimeError("Incorrect Sensus display dimensions")
                panel = root.findChild(QQuickItem, "appPanel")
                expected = (8, 499, 748, 397) if widget else (10, 56, 748, 856)
                if (panel.x(), panel.y(), panel.width(), panel.height()) != expected:
                    raise RuntimeError("Incorrect Sensus app area")
                output = HERE / "build" / ("preview-widget.png" if widget else "preview-full.png")
                output.parent.mkdir(exist_ok=True)
                if not view.grabWindow().save(str(output)):
                    raise RuntimeError("Could not save preview screenshot")
                click("diagnosticsButton")
                page = root.findChild(QQuickItem, "diagnosticsPage")
                if not page.isVisible() or panel.isVisible() or page.size() != panel.size():
                    raise RuntimeError("Diagnostics does not replace the dashboard in its safe area")
                captured = page.property("sheets").toVariant()
                before = root.property("speedMilli")
                root.setProperty("speedMilli", 12300)
                if page.property("sheets").toVariant() != captured:
                    raise RuntimeError("Readings changed during a photo snapshot")
                if not args.offline:
                    click("diagnosticsRefresh")
                    if page.property("sheets").toVariant()[0][1][1] != "12.3 km/h":
                        raise RuntimeError("Refresh did not capture the new reading")
                root.setProperty("speedMilli", before)
                click("diagnosticsRefresh")
                for index in range(5):
                    if index:
                        click("diagnosticsNext")
                    QTest.qWait(80)
                    if page.property("sheet") != index:
                        raise RuntimeError("Incorrect diagnostic page")
                    if widget and not view.grabWindow().save(str(output.parent / f"diagnostics-{index+1}.png")):
                        raise RuntimeError("Could not save diagnostics screenshot")
                click("diagnosticsPrev")
                click("diagnosticsRefresh")
                click("diagnosticsBack")
                if not panel.isVisible() or page.isVisible() or page.property("sheet") != 0:
                    raise RuntimeError("Back did not restore the dashboard")
                if widget:
                    layout(False)
            if args.offline:
                if root.property("connected") or root.property("hasTrip"):
                    raise RuntimeError("Offline preview displayed readings")
            else:
                click("archiveButton")
                if not root.property("confirming") or not root.property("hasTrip"):
                    raise RuntimeError("Missing new trip confirmation")
                click("archiveButton")
                if root.property("hasTrip") or root.property("historySize") != 1:
                    raise RuntimeError("Trip was not archived")
                click("historyButton")
                if root.property("metres") != 104000 or root.property("inWh") != 3200:
                    raise RuntimeError("Incorrect saved trip")
                click("historyButton")
                if root.property("tripIndex") != 0:
                    raise RuntimeError("Could not return to current trip")
            if errors:
                raise RuntimeError("QML emitted warnings")
            print("PASS: powertrain widget, expanded layout and trip state.")
            app.exit(0)
        except Exception as error:
            print(f"Preview check failed: {error}", file=sys.stderr)
            app.exit(1)

    if args.check:
        QTimer.singleShot(200, check)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
