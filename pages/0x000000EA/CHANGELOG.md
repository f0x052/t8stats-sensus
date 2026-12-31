# t8stats-sensus changelog

## 0.1.17

Package ID **0x000000EA**, application version code **7**. Notes summarize the
source project's merged change 6, commit
`9ea69b5dcc736621e098949a41565d6f6bdadc1e`.

- Capture per-trip min/max ranges for changing diagnostics while retaining
  cumulative distance, fuel and energy as single totals.
- Preserve captured ranges through restarts and the five-trip history, migrate
  existing totals in the same data folder, and keep diagnostic pages frozen
  for photographs. Version 1/2 trip data in that folder is preserved.
- Add an experimental read-only native Sensus reader for speed and raw
  current/average consumption, isolated in a helper process with failure
  reporting.
- Keep raw native readings out of trip calculations and mark unsupported HV
  battery readings and unknown consumption units.
- Compare QtVictoriaIF with independent AppSettingLib raw current/average fuel
  and unit getters on page 6; include raw average speed and distance to empty.
- Change the identifier to avoid the ID also used by Engine Monitor. This is a
  separate installation and does not import history from the obsolete ID.
  Remove the obsolete package and documentation from this catalog.

### Hardware limitations

The reconstructed interface is documented for IHU 3.2 but unverified in this car.
Repeated default or stale cache values do not prove live measurements. No verified
fuel-flow or HV battery feed is included. Test only while parked in P with the
parking brake on; photograph Diagnostics pages 1, 2 and 6 and check responsiveness.

See the [app page](README.md) for package provenance and precautions.

## 0.1.11 - initial catalog release (obsolete)

The initial catalog release used package ID `0x000000E7`, build version
`v0.1.11` and application version code 5. This package is no longer distributed;
its identifier is also used by Engine Monitor.

- Separate petrol and electricity consumption calculations based on each
  source's active distance, with incoming and net battery energy tracked
  separately.
- Persistent current trip and five previous trips, half/full-screen layouts
  and five-page diagnostic snapshots.
- Read-only head-unit configuration diagnostics. This build had no live
  vehicle-data provider; the native app waited for readings.
- Initial catalog, app page and package provenance. The supplied archive's
  wrapping `pkg/` prefix was removed for SPAppstore without changing payload
  files, and license notices were preserved.

Installation and runtime were untested on hardware, and no tested IHU
compatibility was claimed. This entry preserves release documentation only;
there is no package download or catalog version-history entry for this build.
