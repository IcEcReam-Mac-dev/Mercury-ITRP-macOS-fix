# NOTICE

**English** | [简体中文](NOTICE.zh-CN.md)

This repository is a third-party modification. It is **not** an official Mercury, WineMetalGL or
iterationRP release, and is not endorsed by any of their authors.

New contributions in this repository: Copyright (c) 2026 IcEcReam-Mac-dev,
SPDX-License-Identifier: LGPL-3.0-or-later (see `LICENSE`).

## Upstream projects

| Project | URL | License |
|---|---|---|
| Mercury | https://github.com/pparanoiidd/mercury | LGPL-3.0-or-later |
| WineMetalGL | https://github.com/metalsharp/WineMetalGL | LGPL-3.0-or-later |

This project is built on Mercury and uses no code from iterationRP; it is only the shader pack it
is tested with. No shader pack files are included.

## What was changed

### The jar (`Mercury-ITRP-macOS-fix-0.4.0.jar`, release `v0.4.0`)

Built from the official `mercury-0.4.0.jar` with three changes (verified against the official
release: only these three entries differ):

1. `natives/macos-arm64/libwinemetalgl.dylib`
   Replaced with a build of WineMetalGL from upstream tag `winemetalgl-4.10.0`
   (`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`) carrying the changes on branch
   `fix/macos-shader-compat` (tag `macos-compat-0.4.0-wmgl4.10.0`) of the WineMetalGL fork
   https://github.com/IcEcReam-Mac-dev/WineMetalGL.

2. `natives/macos-arm64/fingerprint.txt`
   Set to the first 16 characters of the new core's SHA-256 (`515fd8375a7cddeb`), so the modified
   core is staged into a cache directory of its own. The official value is `68bcd306097d6f54`.

3. `META-INF/MODIFIED-NOTICE.txt`
   Added a modification notice.

Everything else in the jar is the original Mercury 0.4.0 content. The jar retains `META-INF/LICENSE`
(LGPLv3), `META-INF/licenses/winemetalgl/LICENSE` and the seven WineMetalGL third-party license
files. No `.fsh`, `.vsh`, `.glsl` or shader `.zip` file is present in the jar.

All three loader front ends of the official build are kept as they are — Fabric
(`fabric.mod.json`), NeoForge (`META-INF/mercury-neoforge-mod.jar`) and Forge
(`META-INF/mercury-forge-mod.jar`); none of them was modified, so the in-game mod list shows
`Mercury 0.4.0` by `pparanoiidd` (same mod id, kept for drop-in replacement).

### The WineMetalGL changes (fork branch `fix/macos-shader-compat`, tag `macos-compat-0.4.0-wmgl4.10.0`)

Maintained in the WineMetalGL fork https://github.com/IcEcReam-Mac-dev/WineMetalGL as three commits
on top of upstream `3e4c7d295e4a7bdf700dcff475ed6114a46c5680`. Diff against the base:
https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0

Five files, +323 / -3:

| File | Change |
|---|---|
| `src/core/shader/tolerance.h` | Declares the new tolerance rule |
| `src/core/shader/tolerance.cpp` | Adds `withConstInitializersInMain()` and the const-error branch in `compileTolerant` |
| `src/core/texture_storage.mm` | `imageView()` falls back to the texture's own format when the declared format differs in component type |
| `tests/host/shader_tests.cpp` | Adds `shader_tolerates_global_const_initializers` |
| `tests/gpu/modern_extension_tests.cpp` | Adds `gpu_subgroup_sum_reduction` and `gpu_image_format_mismatch_write` |

The change implements generic compiler tolerance and texture-format handling; the GLSL snippets
in comments and tests are simplified examples.

## Obtaining the source

The complete corresponding source is the WineMetalGL fork at tag `macos-compat-0.4.0-wmgl4.10.0` (three
commits on top of the upstream baseline), together with the upstream Mercury source:

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.4.0-wmgl4.10.0
```

Diff against the upstream baseline:
https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0

Build and repack steps: `BUILD.md` and `scripts/`.

Mercury 0.4.0 source: https://github.com/pparanoiidd/mercury tag `v0.4.0`.

Written offer: for at least three (3) years from the date of a release, the maintainer offers,
to anyone who receives that release, the complete corresponding source on a medium customarily
used for software interchange, for no more than the cost of physically performing distribution.
Request it via https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/issues, stating the
release tag. See `SOURCE-OFFER.md`.

## Statements

- This project is not endorsed by the authors of Mercury, WineMetalGL or iterationRP.
- Use at your own risk.
