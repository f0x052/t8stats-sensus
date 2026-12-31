# t8stats-sensus

An experimental, unofficial consumption tracker for Volvo T8 models with Sensus,
targeting the 2020 XC90 T8. It tracks petrol and electricity consumption separately,
with trip history and diagnostics.

**Native readings are experimental: no verified fuel-flow or HV battery feed is
included, and the interface has not been verified in this car.** Verify package
ID `0x000000EA` is unused on your unit before installing. It installs separately
from the obsolete identifier and does not import that installation's history.

## SPAppstore repository

This repository hosts the app package and a non-discoverable
[SPAppstore catalog](spappstore.json). Add `f0x052/t8stats-sensus` manually in
SPAppstore to use this repository.

- [App details and precautions](pages/0x000000EA/README.md)
- [Changelog](pages/0x000000EA/CHANGELOG.md)
- [App package 0.1.17](packages/0x000000EA-0.1.17.zip) (not a USB VBF)

## License

The app is distributed under
[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/).
The package includes license and third-party notices.

Required Notice: Copyright (c) 2026 aaayd (https://github.com/aaayd)
