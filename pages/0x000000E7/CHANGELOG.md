# t8stats-sensus changelog

## 0.1.11 - updated build

- Update to the user-supplied build with manifest `BuildVersion = "v0.1.11"`
  and `ApplicationVersion = 5`. Package ID remains `0x000000E7`.
- The display version was revised from `0.3.1` to `0.1.11`; the higher version
  code `5` makes this the newer build for SPAppstore updates.
- Compared with the previous package, the manifest and executable changed;
  QML, icons and license notices are unchanged. No additional feature changes
  are inferred from the binary.
- Repackage the new ZIP at the archive root without changing any supplied file
  contents. Only the current build is distributed in this catalog.

## 0.3.1 - experimental source snapshot

Source version code: **4**. Release tag:
`ci-a8eb9ccee1010cb8bd56411f76d9721201550fa3`.
The supplied package manifest confirms build version `v0.3.1` and application
version code `4`. These notes summarize the source and recorded history at that
commit, not a comparison against an earlier published app version.

### App capabilities in this snapshot

- Separate petrol and electricity consumption calculations based on each
  source's active distance, with incoming and net battery energy tracked
  separately.
- Persistent current trip and five previous trips, with half/full-screen layouts
  and five-page diagnostic snapshots.
- Read-only head-unit configuration diagnostics. No live vehicle-data provider
  is bundled; the native app waits for readings.

### Recorded build and distribution changes

- Publish separate package ZIP and standalone USB VBF prerelease assets after
  successful main builds, using a commit-specific CI release tag
  (source commit `a8eb9ccee101`).
- Close configuration and manifest files reliably and isolate CI dependencies
  in per-job virtual environments (source commit `8eb0842f31a6`).
- Queue workflow runs without cancelling earlier runs (source commit
  `641d6c79c3a5`) and adapt CI to Forgejo (source commit `420cd342bc0d`).
- Add self-checked USB VBF packaging and compatibility precautions
  (source commit `447f6a08c8db`).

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
