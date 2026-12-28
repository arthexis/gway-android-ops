# GWay Android Ops

Host-side Android tooling for GWay Remote. This first extraction contains only pure UI targeting and navigation. It cannot access USB, install an APK, start a listener or register a provider.

Run `python3 -B -m unittest discover -s tests -v` on Python 3.11. The suite uses synthetic data and requires no credentials, SDK or network.

## Provenance

The two Python modules under `gway_android_ops/android_*.py` are unchanged from [arthexis/gway-remote at 7d4953b](https://github.com/arthexis/gway-remote/tree/7d4953b71bf24051d1d9d35ced3f8d3cd1f3666e/gway_remote). Their SHA-256 values are pinned by the extraction test. No upstream Git history, private fixtures or deployment settings are included. No new license is granted here.

## Boundary

Remote authenticates callers, authorizes operations, transports requests and discovers providers. Keep source ID `android` and the public `android__*` contract. The [companion app](https://github.com/arthexis/gway-android) owns APK and app tests. Remote still serves the existing provider pending compatibility and field approval. See [media handoff](https://github.com/arthexis/gway-remote/issues/1302).
