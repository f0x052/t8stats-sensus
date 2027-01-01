# t8stats-sensus changelog

## 0.1.26

Package ID **0x000000EA**, application version code **11**. Source build `v0.1.26`, commit `9147032ce089e19aac4fe00669d89c4b01f15f86`.

### Isolate Sensus Qt startup and touch handling in a minimal tile

Source commit `0f07d7fb4f38e1f24d3c60d27dd349f4a498fd8b`.

Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>

### Publish ZIP and SPAppstore catalog to GitHub ([#8](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/pulls/8))

#### Summary
- Add a manual Forgejo workflow to publish the latest build ZIP to `packages/0x000000EA-{version}.zip` in `f0x052/t8stats-sensus`.
- Commit the unchanged ZIP, `pages/0x000000EA/CHANGELOG.md`, and `spappstore.json` together on the GitHub default branch; do not create GitHub releases or tags.
- Read the version code from the ZIP manifest and calculate the exact size and SHA-256. Archive the previous catalog version in `versions`, preserving older versions and unrelated metadata.
- Generate changelog entries from merged source PR titles/descriptions between build tags, or commit messages for direct commits.
- Keep the `T8STATS_GITHUB_RELEASE_TOKEN` secret. Reject conflicting versions and concurrent branch changes; identical reruns are no-ops.
- Integrate the current main startup-test changes without restoring the removed tracker or vehicle reader.

#### Validation
- All 16 tests pass with Python 3.13, including nine publishing tests.
- Ruff fatal-error checks, workflow YAML parsing, and diff whitespace checks pass.
- Read-only live validation confirms build 0.1.18: manifest version code 8, ZIP layout/hash, previous version 0.1.17 history, and source commit changelog.
- No GitHub publishing was dispatched; no catalog files or releases were changed remotely.

### Format publishing documentation ([#9](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/pulls/9))

#### Summary
Separate the catalog publishing description from its setup link with one blank line in README.md. No behavior changes.

This formatting-only PR provides a small change for testing the post-merge build and manual SPAppstore catalog publishing workflow.

#### Validation
The net diff against main is one blank line in README.md; whitespace checks pass. Publishing has not been dispatched.

### Fix private Forgejo ZIP downloads ([#10](https://git.home.redfoxstudio.sk/fox/t8stats-sensus/pulls/10))

#### Summary
Fix the HTTP 404 when run 24 downloads the private Forgejo release ZIP. The automatic workflow token reads API metadata, but the private browser asset URL rejects it.

- Add `T8STATS_FORGEJO_READ_TOKEN`, a Forgejo personal access token with `read:repository` permission restricted to `fox/t8stats-sensus`, for ZIP downloads only.
- Keep the automatic Forgejo token for source API reads and the existing `T8STATS_GITHUB_RELEASE_TOKEN` for GitHub writes.
- Fail clearly when the download secret is missing or asset authentication returns 401/403/404, before any GitHub writes.
- Document token setup; preserve catalog, changelog and atomic publishing behavior.

#### Evidence and validation
- Run 24 job 1307 failed in `request(download, source_token)` with HTTP 404, before reaching any GitHub requests.
- Read-only download with a Forgejo personal access token retrieves the actual 0.1.23 ZIP successfully (14,037 bytes).
- All 18 tests pass on Python 3.13, including separate download-token use and authentication-failure regression cases.
- Ruff, whitespace checks and workflow secret wiring validation pass.
- The new secret has not been configured and publishing has not been rerun.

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
