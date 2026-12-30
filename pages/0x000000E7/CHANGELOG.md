# t8stats-sensus changelog

## 0.1.11 - initial catalog release

Version **0.1.11** is the starting point for this catalog. The supplied package
manifest declares `BuildVersion = "v0.1.11"`, `ApplicationVersion = 5` and
package ID `0x000000E7`.

### App capabilities

- Separate petrol and electricity consumption calculations based on each
  source's active distance, with incoming and net battery energy tracked
  separately.
- Persistent current trip and five previous trips, with half/full-screen layouts
  and five-page diagnostic snapshots.
- Read-only head-unit configuration diagnostics. No live vehicle-data provider
  is bundled; the native app waits for readings.

### Catalog distribution

- Mirror the supplied package with its wrapping `pkg/` prefix removed, placing
  `ManifestFile.ini` at the ZIP root as SPAppstore requires. File contents are
  unchanged; the catalog records the mirrored ZIP's actual size and SHA-256.
- Add the app summary, this changelog and an app page with source references,
  package provenance and experimental-status warnings.

### Limitations

Installation and native runtime behavior are untested on hardware. Package ID
`0x000000E7` remains a development placeholder, not a reserved ID. No tested IHU
version is asserted. The manifest declares all IHU generations, so the catalog
applies no generation filter; this is not evidence of tested compatibility.

See the [app page](README.md) for functionality, source references and precautions.
