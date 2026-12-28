# GWay Android Ops

Host-side Android tooling for GWay Remote. This extraction contains pure UI targeting, navigation and bounded execution contracts. It cannot access USB, install an APK, start a listener or register a provider.

Run `python3 -B -m unittest discover -s tests -v` on Python 3.11. The suite uses synthetic data and requires no credentials, SDK or network.

## Provenance

The three Python modules under `gway_android_ops/android_*.py` are unchanged from [arthexis/gway-remote at 7d4953b](https://github.com/arthexis/gway-remote/tree/7d4953b71bf24051d1d9d35ced3f8d3cd1f3666e/gway_remote). Their SHA-256 values are pinned by the extraction test. No upstream Git history, private fixtures or deployment settings are included. No new license is granted here.

## Boundary

Remote authenticates callers, authorizes operations, transports requests and discovers providers. Keep source ID `android` and the public `android__*` contract. The [companion app](https://github.com/arthexis/gway-android) owns APK and app tests. Remote still serves the existing provider pending compatibility and field approval. See [media handoff](https://github.com/arthexis/gway-remote/issues/1302).

## Compatibility and installation rehearsal

The provider-side tools/list snapshot in tests/catalog.json comes from the same Remote revision, before gateway node injection. It contains schemas only. The pinned digest detects drift in the baseline. Comparing a live replacement stdio provider is still pending.

With Ansible Core 2.19.5 installed on Linux, run `bash deploy.sh --lab "$(git rev-parse HEAD)"` from a clean checkout. It extracts only the selected commit, checks both playbooks, stages host modules, registers a disposable v1 manifest and runs the offline catalog probe. A second install must report zero changes. Rollback verifies the revision and restores the exact prior fixture. The probe cannot serve MCP. The script refuses production arguments. It never writes the system catalog.

## Required checks for main

After a successful PR run, an administrator should require these GitHub Actions checks by exact name with strict up-to-date branches and PR review.

- Android Ops Python lab
- Android Ops MCP contract
- Android Ops security and compatibility
- Android Ops Ansible and deploy

No production deployment runs on push. Keep the existing Remote manifest writer until the real runtime, receipt verification, coordinated handoff and field rollback are approved in [the migration plan](https://github.com/arthexis/gway-android-ops/issues/1).
