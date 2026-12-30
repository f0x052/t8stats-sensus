# t8stats-sensus

An unofficial, experimental Volvo Sensus home-screen widget targeting the 2020
XC90 T8. It calculates petrol and electricity consumption separately, using the
distance for which each energy source was active rather than the whole trip.

**No live vehicle-data provider is included. The native app waits for data and
has not been tested in a car.** Only the macOS preview supplies simulated readings.

## Features

- Separate petrol (L/100 km) and electricity (kWh/100 km) averages. Both can count
  the same distance; stationary consumption adds fuel or energy but no distance.
- Separate incoming battery energy, including regeneration and other charging,
  plus net energy use. The incoming/used ratio is not braking efficiency.
- Current trip and five previous trips, with recording continuing while browsing
  history or while the running app's tile is collapsed. Saved trips resume after
  restart without counting time when the app was closed.
- Five-page diagnostics with a fixed snapshot and a read-only head-unit
  configuration lookup. Configuration codes are not live powertrain readings.

## Status and compatibility

The package manifest declares build version **v0.1.11**, application version
code **5**, and package ID **0x000000E7**.
The catalog display name remains `t8stats-sensus`; the manifest's application
name is `T8StatsSensus`. The ID is a development placeholder, not a reserved ID:
verify it is unused on the target unit before installation.

The native target is Windows CE 7 ARM with Qt 5.1 on SPA Sensus. No specific IHU
version is claimed as tested or compatible. The manifest declares
`IhuGenerations = "ALL"`; the catalog omits `ihu` to apply no generation filter,
not to assert tested compatibility. Unofficial software can damage a
head unit; test only while parked. No vehicle controls, background service or
network-permission changes are included.

The catalog references a ZIP containing the app files at its root, ready for
SPAppstore's package-layout checks. This is not a USB VBF. For the separate
experimental USB installation route, consult the source's precautions before attempting an
installation. USB software part numbers and two-letter update versions are not
proof of compatibility. Units requiring signed packages are unsupported.

## Package provenance

The supplied `T8StatsSensus-pkg_v0.1.11.zip` is 26,051 bytes, with SHA-256:

```text
4db2e084d42cb446734f480ba8fca07c073571cd18b2a2e710afff8bd9d05a0c
```

It contains a wrapping `pkg/` directory. The mirrored
[`0x000000E7-0.1.11.zip`](../../packages/0x000000E7-0.1.11.zip) removes only that
directory prefix to meet SPAppstore's root-manifest requirement. Every file's
contents, including the executable, manifest, QML, icons and license notices,
are byte-identical to the supplied archive. The mirrored ZIP is 26,602 bytes,
with SHA-256:

```text
16b4dcd9ce91d428fa62f5581a0a20e08ba5d9adba3487bf6fdc907391765450
```

No package code was executed during inspection, and no files were rebuilt.

## Source and notices

The feature overview summarizes the source project's `README.md`, `DEVELOPMENT.md` and
`app.conf` at commit `a8eb9ccee1010cb8bd56411f76d9721201550fa3`, used for
experimental release `ci-a8eb9ccee1010cb8bd56411f76d9721201550fa3`.
Current package identity and version were read from the supplied 0.1.11 archive;
no source commit has been established for that newer build.

The app uses the [PolyForm Noncommercial 1.0.0 license](https://polyformproject.org/licenses/noncommercial/1.0.0/).
Its native shell and build tools are adapted from
[SPAppstore](https://github.com/aaayd/SPAppstore); the bundled OpenIHU SDK retains
its MIT license.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)
