# t8stats-sensus changelog

## 0.3.1 - experimental source snapshot

Source version code: **4**. Release tag:
`ci-a8eb9ccee1010cb8bd56411f76d9721201550fa3`.
These notes summarize the source and recorded history at that commit, not a
verified package manifest or a comparison against an earlier published app
version.

### App capabilities in this snapshot

- Separate petrol and electricity consumption calculations based on each
  source's active distance, with incoming and net battery energy tracked
  separately.
- Persistent current trip and five previous trips, with half/full-screen layouts
  and five-page diagnostic snapshots.
- Read-only head-unit configuration diagnostics. No live vehicle-data provider
  is bundled; the native app waits for readings.

### Recorded build and distribution changes

- [Publish separate package ZIP and standalone USB VBF prerelease assets](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/commit/a8eb9ccee1010cb8bd56411f76d9721201550fa3)
  after successful main builds, using a commit-specific CI release tag.
- [Close configuration and manifest files reliably and isolate CI dependencies](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/commit/8eb0842f31a6)
  in per-job virtual environments.
- [Queue workflow runs without cancelling earlier runs](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/commit/641d6c79c3a5)
  and [adapt CI to Forgejo](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/commit/420cd342bc0d).
- [Add self-checked USB VBF packaging and compatibility precautions](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/commit/447f6a08c8db).

### Limitations

Installation and native runtime behavior are untested on hardware. Package ID
`0x000000E7` remains a development placeholder, not a reserved ID. No tested IHU
version is asserted. The release archive is not yet mirrored here or verified
against its manifest.

See the [app page](README.md) for functionality, source references and precautions.
