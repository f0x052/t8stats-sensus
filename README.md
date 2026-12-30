# T8StatsSensus

An unofficial Volvo Sensus home-screen widget for the 2020 XC90 T8. It tracks
petrol and electricity consumption separately, using the distance each energy
source was active rather than the full trip distance.

**Status: experimental.** The macOS preview uses simulated readings. The native
app has not been tested in a car and does not yet have a live vehicle data source.

## How it counts distance

- **Petrol (L/100 km):** counts distance whenever the engine consumes fuel,
  even if it is only charging the battery.
- **Electricity (kWh/100 km):** counts distance whenever the high-voltage
  battery discharges, including power used by accessories.

If both are active for 5 km, each gets 5 km. The trip distance is still 5 km.
While stopped, fuel and energy use still count, but distance does not.

The widget also tracks incoming energy separately. This includes regenerative
braking and other charging, so it is not a braking-only measurement.

## Try it on macOS

With macOS 14+, Python 3.13 and the Xcode Command Line Tools installed, run
these commands from the project folder:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python preview.py
```

The preview opens the 748 × 397 widget with a sample trip. Tap **Diagnostics**
to browse five pages of readings captured at the same moment. Use **Refresh**
for a new snapshot or run `python preview.py --offline` to see the widget
without simulated data.

## Native build

Run `python build.py package` in the same environment. The Windows CE ARM
package is written to `build/pkg/`. The package ID is a development placeholder,
not a reserved ID. See the [development notes](DEVELOPMENT.md) for build
details, trip history, diagnostics and the vehicle data interface.

## USB installation package

GitHub Actions builds and uploads the app folder and VBF **only after a merge
to `main` and successful checks**, not from pull requests. Download them from
the merged commit's **CI** run under **Artifacts**; they are retained for seven
days. `USBVersion` in `app.conf` supplies the two-letter USB version and must be
chosen for your car before installation. It starts at `AA`, following the
referenced app's example; it is not automatically incremented.

For a manual build from a merged checkout:

```sh
python build.py usb AB
```

This builds the app and writes a self-checked VBF to `build/usb/`. `AB` is an
example USB update version, not the app version: choose new two-uppercase-letter
versions for subsequent installations. The default USB software part number is
`31667039`; an alternative is explicit, for example `python build.py usb AC 32218469`.
These defaults follow the referenced community app, not verified compatibility
with your car.

On compatible Sensus units the app-only VBF uses the USB/Gracenote update path;
SPAppstore does not need to be installed first. **This project's USB installation
has not been tested on hardware.** Verify the package ID is unused and read the
[USB installation precautions](DEVELOPMENT.md#usb-installation) before installing.
Units requiring signed packages are not supported by this unsigned packager.

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE.md). The native shell and build tools
are adapted from [SPAppstore](https://github.com/aaayd/SPAppstore).
The bundled OpenIHU SDK retains its [MIT licence](ihu/openihu/LICENSE).
