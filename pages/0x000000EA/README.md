# t8stats-sensus

An unofficial, experimental Volvo Sensus home-screen widget targeting the 2020
XC90 T8. It calculates petrol and electricity consumption separately using each
energy source's active distance, with persistent trip history and diagnostics.

## Features

- Separate petrol (L/100 km) and electricity (kWh/100 km) averages based on each
  source's active distance. Both can count the same distance; stationary
  consumption adds fuel or energy but no distance.
- Separate incoming battery energy, including regeneration and other charging,
  and net energy use. The incoming/used ratio is not braking efficiency.
  These calculations require suitable input readings.
- Current trip and five previous trips, with persistent totals and per-trip
  min/max ranges for changing diagnostic readings.
  Recording continues while browsing history or while the running app's tile
  is collapsed. Trips resume after restart without counting time when the app
  was closed.
- Frozen diagnostic pages for photographs, including an experimental read-only
  native Sensus reader isolated in a helper process with failure reporting.
- Page 6 compares QtVictoriaIF and independent AppSettingLib raw current/average
  consumption and unit getters. Raw average speed and distance to empty are
  also available.

**Native raw readings are kept out of trip calculations.** There is no verified
fuel-flow or HV battery feed. Consumption units may be unknown, and repeated
default or stale cache values do not prove live measurements.

## Identity and installation

The supplied package manifest declares version **v0.1.17**, application version
code **7**, and package ID **0x000000EA**. Its application name is
`T8StatsSensus`; the catalog display name is `t8stats-sensus`.

The ID changed because the old ID is also used by Engine Monitor. Verify the new
ID is unused on your unit before installation. This installs separately and
does not import the old ID's trip history. The obsolete package is no longer
distributed by this catalog.

Version 0.1.11 was the initial catalog release under ID `0x000000E7` (version
code 5). It is now obsolete and is retained only as documentation history in
the [changelog](CHANGELOG.md), not as an available package or catalog entry.

The native target is Windows CE ARM with Qt on SPA Sensus. The reconstructed
native interface is documented for IHU 3.2 but has not been verified in this
car. The manifest declares `IhuGenerations = "ALL"`; omitting `ihu` applies no
generation filter, not a claim of tested compatibility.

Unofficial software can damage a head unit. For the first hardware check, park
in P with the parking brake on, photograph Diagnostics pages 1, 2 and 6, and
confirm the screen stays responsive. Do not operate or troubleshoot it while
driving. Installation and runtime behavior remain unverified on hardware.

The [package ZIP](../../packages/0x000000EA-0.1.17.zip) is for SPAppstore, not a
USB VBF. Units requiring signed packages are unsupported.

## Package provenance

The user-supplied `T8StatsSensus-pkg_v0.1.17.zip` already places
`ManifestFile.ini` at the archive root. The distributed ZIP is an unchanged copy,
including executable, QML, icons and license notices.

Size: **32,058 bytes**. SHA-256:

```text
be2be5285fc04c67f2c589437215902e9295ceb6bbfec7139d8ab296aafc1514
```

No package code was executed or rebuilt. The [changelog](CHANGELOG.md) summarizes
the source project's merged change 6, commit
`9ea69b5dcc736621e098949a41565d6f6bdadc1e`; package identity and version come
directly from the supplied manifest.

## Notices

The app uses the [PolyForm Noncommercial 1.0.0 license](https://polyformproject.org/licenses/noncommercial/1.0.0/).
Its native shell and build tools are adapted from
[SPAppstore](https://github.com/aaayd/SPAppstore). The package includes license
and third-party notices, including the OpenIHU SDK's MIT license.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)
