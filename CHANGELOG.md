# Changelog

## [0.3.2](https://github.com/iloveitaly/lunchmoney-venmo-track/compare/v0.3.1...v0.3.2) (2026-12-19)


### Bug Fixes

* **ci:** drop --locked from uv sync and update uv.lock for 0.3.1 ([ab504c7](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/ab504c7894050937e969074ae898eef20440ec4d))
* **ci:** enable mise locked mode in mise.toml instead of railpack env ([7633988](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/7633988de836e2b1e5c77f7004b9ccc0c1a1c8b4))
* **ci:** lock gronx in mise.lock v5 and split docker publish job ([f767a3c](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/f767a3c775b0a8787cac46effad305c405df1100))

## [0.3.1](https://github.com/iloveitaly/lunchmoney-venmo-track/compare/v0.3.0...v0.3.1) (2026-12-19)


### Bug Fixes

* **venmo:** fail on unmatched remaining balance and ignore seen income ([9b6a030](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/9b6a03078dc56b8a53a99bb02f067e70c69383c0))
* **venmo:** raise error on unmatched remaining balance ([9b6a030](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/9b6a03078dc56b8a53a99bb02f067e70c69383c0))

## [0.3.0](https://github.com/iloveitaly/lunchmoney-venmo-track/compare/v0.2.0...v0.3.0) (2026-10-01)


### Features

* **cli:** add get-access-token command ([2763467](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/276346721329b1ba47a948e9d18f2f6c0adb44c9))
* **lunchmoney:** migrate from lunchable to lunchmoney-python ([7ea6574](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/7ea657427c1e25f226f204cdd0b6bde75c2ec324))


### Bug Fixes

* **cli:** omit device_id when retrieving access token if unset ([8b4430c](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/8b4430c27b73be412cded5ee7369adf7031d5cce))
* resolve ruff and pyright lint errors in cli and lunchmoney ([8b4430c](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/8b4430c27b73be412cded5ee7369adf7031d5cce))


### Documentation

* document Docker usage and standardize environment configuration ([14f1359](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/14f1359a1dd32688332bfad4dd7bea1a0790d722))

## [0.2.0](https://github.com/iloveitaly/lunchmoney-venmo-track/compare/v0.1.1...v0.2.0) (2026-09-05)


### Features

* add build command aliases in Justfile ([54f405f](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/54f405f81074eec404817e3ce9d0686f1f138128))
* add image-build recipe aliases ([54f405f](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/54f405f81074eec404817e3ce9d0686f1f138128))

## [0.1.1](https://github.com/iloveitaly/lunchmoney-venmo-track/compare/v0.1.0...v0.1.1) (2026-09-05)


### Bug Fixes

* **ci:** grant id-token permission to publish job ([ba51df1](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/ba51df1b9ef0010296d7bc808e44087b46513598))

## 0.1.0 (2026-09-05)


### Features

* add cli, lunchmoney sync, and venmo transaction processing ([775e691](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/775e691f9c61ec182639cbda2f7ae7ba1d711fc0))
* add heartbeat ping after successful execution ([df036de](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/df036dec3faeede1d1599df1edb9ea6271105343))
* implement skip-transfer mode and improve transaction matching ([11d26d0](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/11d26d0ebcbbdccb8c7a4d72841469e28b74fcab))
* **test:** add test suite for cli, lunchmoney, and utility modules ([eeaccd6](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/eeaccd638aaaa0b634e08080afff3932ad1e689c))


### Bug Fixes

* correct logic for determining transaction type ([f286545](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/f286545b707f58c41b717181a925baac38722a6e))


### Documentation

* add .envrc-example with required env vars ([320f284](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/320f284ef07e4688d7a70bf27fb9ffa33bdb6072))
* rewrite README with usage, setup and integration details ([2dadc2a](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/2dadc2aa31c641ef97b61b7c1ba4913c67314f17))
* update developer instructions and add AI context files ([686faa3](https://github.com/iloveitaly/lunchmoney-venmo-track/commit/686faa32d43d1d84f2a6c1e8806743d9ca6b0656))
