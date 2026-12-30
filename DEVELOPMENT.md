# T8StatsSensus development notes

Offline consumption tracker for a 2020 XC90 T8 on SPA Sensus (Windows CE 7,
ARM, Qt 5.1). The Mac preview runs the same C++ calculations and QML using Qt 6.
**No live vehicle adapter is included.** The native app waits for data; only
the desktop preview generates demo readings.

Distance is integrated from speed once per interval. Positive fuel flow counts
that distance towards petrol, and any HV battery discharge counts it towards
electricity, including auxiliary loads. Both may count the same distance.
Stationary use adds litres or kWh but no distance. Each average uses its own
active distance and stays blank until at least one metre is accumulated.
Incoming battery energy is separate from gross use and includes all charging,
not just braking. Net use subtracts incoming energy. The incoming/used ratio
can exceed 100% and is not a measure of braking efficiency.

In full screen, confirm **Save & start new trip** to archive a trip. **Previous
trip** cycles through the five most recent trips, then returns to the current
one. Recording continues while browsing and while the app process is running
with its tile collapsed. Trips resume on restart, without counting time while
the app was closed. Native history is saved in `data/trips.bin` every 30 seconds
when updated, on archive and on normal exit, with the previous save in `trips.bak`.

## Photographing diagnostics

While parked, tap **Diagnostics**. Photograph pages 1–5 using **Next**. The
timestamp and readings stay fixed across pages while recording continues.
**Refresh** takes another snapshot; **Back** restores the same dashboard.
The pages show powertrain inputs, feed and display status, head-unit details,
selected trip counters, and raw vehicle configuration codes. No VIN, position,
account details or network identifiers are requested or displayed.

The first visit starts a separate, read-only configuration lookup on the
head unit using `AppSettingLib.dll`, following SPAppstore's `pl_car` getters.
Wait for **Reading...** to finish on page 5 before taking its photo. The app
allows five seconds and caches the result until restart. These are configuration
codes, not real-time measurements. **Unavailable** means a value could not be
read, not zero. Without a telemetry provider the powertrain page will have no
live readings. Diagnostics does not probe vehicle modules or send data anywhere.

## Desktop preview

Use Python 3.10+, macOS 14+ and the Xcode command line tools (`clang++`).

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python preview.py               # home-screen widget (default)
python preview.py --fullscreen  # start expanded
python preview.py --offline     # no demo, no vehicle data
```

The preview shows the full 768 x 1024 display, scaled to fit smaller screens.
Dark margins stand in for the system UI. Fullscreen content occupies 748 x 856
at (10, 56); the widget starts with 748 x 397 usable pixels below the banner
at (8, 499). The widget does not request fullscreen.
The preview is not a Sensus emulator: it does not simulate Windows CE, QtArbiter,
vehicle APIs, or the real Qt 5.1 renderer. It uses no service and no network.
The demo starts with a synthetic 104 km drive and cycles through mixed,
electric, charging and petrol samples. Its history is local to `build/demo-trips.bin`.

```sh
python preview.py --check
python -m unittest test_tracker
```

The preview check exercises both layouts and trip controls without modifying
demo history. Screenshots go under `build/`.

## Continuous integration

The required GitHub Actions check, **Tests and lint**, runs on `ubuntu-latest` with
Python 3.13 and Clang. It runs the tracker unit tests against the shared C++
implementation and checks Python syntax and fatal errors with Ruff. It does
not run the graphical preview or build the Windows CE package.
The tracker binding builds a `.so` shared library on Linux and retains the
`.dylib` build for the macOS preview.

```sh
python -m pip install -r requirements-dev.txt
python -m ruff check --select E9,F63,F7,F82 .
python -m unittest test_tracker
```

Pull requests to `main` require this check, resolved review threads and one
code-owner approval. `.github/CODEOWNERS` assigns all files to `@f0x052`, who
can bypass the approval ruleset through a pull request, but not the CI or
default-branch deletion/force-push protections.

## Read-only vehicle input

The [XC90 catalog](https://github.com/OBDb/Volvo-XC90/blob/main/signalsets/v3/default.json)
lists `XC90_HVBAT_V` (volts), `XC90_HVBAT_CURRENT` (signed amps) and
`XC90_HVBAT_ST_CHG` (percent). The [2017 recordings](https://github.com/OBDb/Volvo-XC90/tree/main/tests/test_cases/2017/commands)
include pack voltage and current. The [2020 support records](https://github.com/OBDb/Volvo-XC90/blob/main/tests/test_cases/2020/command_support.yaml)
include `VSS`, `FUEL_RATE` and `ODO`, but do not confirm those HV signals.
These are diagnostic observations, **not** evidence of a Sensus application API.
The exact car's signal availability, current polarity and sampling rate still need
verification. Do not substitute starter battery readings, SOC changes or charger
voltage for traction battery power.

`view/tracker.h` defines an app-specific 32-byte shared-memory input named
`SensusPowertrainV1`, not a built-in Volvo feed. A separate trusted native
provider would need to supply coherent, fresh readings from an authorized
read-only source. The app sends no diagnostic requests. All fields are 32-bit
little-endian, in order:

| Field | Meaning |
|---|---|
| `sequence` | Unsigned; zero means absent. Writer marks odd before updating and publishes a new nonzero even number after writing, with memory barriers. |
| `tick` | Unsigned CE `GetTickCount()` milliseconds at measurement time |
| `speed`, `fuel` | Nonnegative thousandths of km/h and mL/h |
| `watts` | Signed HV pack power, positive for discharge, negative for charging |
| `millivolts`, `milliamps`, `dischargeSign` | All zero for direct watts. Otherwise set watts to zero and supply paired pack mV and signed mA, with +1 for discharge-positive current or -1 for discharge-negative. |

The reader polls at 4 Hz. Supply complete samples around once per second;
never substitute zero for missing signals. The tracker holds the previous
sample until the next timestamp, ignores duplicates and skips gaps over
2.5 seconds. No vehicle data means no new totals. No cloud login is used.

## Native Sensus package

```sh
source .venv/bin/activate
python build.py package
```

`build/pkg/` contains the Windows CE ARM executable (`T8StatsSensus.exe`), UTF-16 manifest, QML,
icons and licence notices. The build reuses SPAppstore's Zig cross-toolchain,
OpenIHU startup support and HMI shell. No firmware or proprietary Qt DLLs are
included; the native executable uses the unit's own Qt.

The shell handles half/full/collapsed lifecycle events and a transparent safe-area
window. All app-specific UI is in `qml/main.qml`. The `StoreShell` internal class
name and `[store]` shell log prefix are retained from upstream.

**Not tested on hardware.** Package ID `0x000000E7` is a development placeholder,
not a reserved ID. Verify it is unused before installation. Edit `app.conf` for
identity and versions; increment `Version` for every release.

To publish through Homebrew, use SPAppstore's `tools/repo-tool.py` with
`build/pkg/` as the app folder. Persistent settings belong in the sibling `data`
folder, not in `app`. This starter intentionally has no USB/VBF firmware installer,
background service, vehicle controls or network permission changes.

Unofficial software can damage a head unit. Test only while parked.

## Provenance and licence

T8StatsSensus is licensed under [PolyForm Noncommercial 1.0.0](LICENSE.md),
the same licence as [SPAppstore](https://github.com/aaayd/SPAppstore), from
which the native shell and build tooling were adapted. You can use, modify
and share the app for noncommercial purposes. When sharing source or binaries,
include the licence text or its URL and the Required Notice from `LICENSE.md`.

The vendored OpenIHU SDK retains its [MIT licence](ihu/openihu/LICENSE).
Include that notice with distributions containing the SDK or substantial
portions of it. The upstream `THIRD-PARTY.md` also lists BearSSL and CA roots,
which T8StatsSensus does not bundle.
The simple H icon is generated locally by `build.py`.
