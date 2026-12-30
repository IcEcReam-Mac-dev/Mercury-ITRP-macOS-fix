# Corresponding Source Offer

**English** | [简体中文](SOURCE-OFFER.zh-CN.md)

This file is the written offer required for the LGPL-3.0-or-later materials distributed by this
project (release `v0.4.0` and later).

For at least three (3) years from the date of a release, the maintainer offers, to anyone who
receives that release package, a copy of the complete corresponding source on a medium
customarily used for software interchange, for no more than the cost of physically performing
the distribution.

Request it by opening an issue at:
https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/issues

Please state the release tag (`v0.4.0`) and that you are requesting the written source
offer.

## What the corresponding source consists of

1. **WineMetalGL baseline**: upstream repository https://github.com/metalsharp/WineMetalGL at
   tag `winemetalgl-4.10.0` (`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`).
2. **Local modifications**: branch `fix/macos-shader-compat` (tag `macos-compat-0.4.0-wmgl4.10.0`) of the
   WineMetalGL fork https://github.com/IcEcReam-Mac-dev/WineMetalGL — three commits on top of the
   baseline commit above. Diff against the baseline:
   https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0
3. **Build and repack scripts**: `scripts/build_dylib.sh`, `scripts/repack_jar.py`, and the
   expected hashes in `BUILD.md`. The modification notice inserted into the jar is
   `packaging/MODIFIED-NOTICE.txt`.
4. **Mercury**: upstream source at https://github.com/pparanoiidd/mercury tag `v0.4.0`, used as
   the surrounding work into which the modified WineMetalGL dylib is placed.

The release jar itself is a repackaged official `mercury-0.4.0.jar` with the modified core and
`fingerprint.txt` described in `NOTICE.md`.
