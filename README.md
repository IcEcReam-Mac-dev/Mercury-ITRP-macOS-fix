# Mercury-ITRP-macOS-fix

**English** | [简体中文](README.zh-CN.md)

Run the **iterationRP (itRP)** shader pack on an **Apple Silicon Mac** without modifying a single byte of the shader pack.

Upstream projects: [Mercury](https://github.com/pparanoiidd/mercury) (LGPL-3.0-or-later) and
[WineMetalGL](https://github.com/metalsharp/WineMetalGL) (LGPL-3.0-or-later).

This repository provides a jar repackaged from the official Mercury 0.4.0, the notes behind the
two fixes, and scripts to build and repack it. **The only source change is in WineMetalGL**: it is
kept as three commits on the
[`fix/macos-shader-compat`](https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0)
branch (tag `macos-compat-0.4.0-wmgl4.10.0`) of the WineMetalGL fork
[`IcEcReam-Mac-dev/WineMetalGL`](https://github.com/IcEcReam-Mac-dev/WineMetalGL) and touches five
files. To export them as patch files, run `git format-patch 3e4c7d295e4a7bdf700dcff475ed6114a46c5680..macos-compat-0.4.0-wmgl4.10.0` in that fork.

> This project is built on Mercury; iterationRP is the shader pack it is tested with. No shader
> pack is included — obtain it from its author's own channels.

## What it does

| Shader pack | Official Mercury | This build |
|---|---|---|
| iterationRP 0.8.31 (original zip) | fails to compile, falls back to vanilla rendering | renders correctly |

## Compatibility

The jar is the official Mercury 0.4.0 universal jar with only the native core swapped and no
Minecraft version pinned. **Every Minecraft version from 1.21.1 up** and **all three loaders —
Fabric, NeoForge, Forge** — can run iterationRP 0.8.31 (original zip) directly, with no changes to
the shader pack:

| Loader | Front end in the jar |
|---|---|
| Fabric | `fabric.mod.json` (Fabric Loader 0.14.0+) |
| NeoForge | `META-INF/mercury-neoforge-mod.jar` |
| Forge | `META-INF/mercury-forge-mod.jar` (Forge 40+) |

Tested on: M4, M6, M5 Pro, M3 Max.

## Install

1. Download `Mercury-ITRP-macOS-fix-0.4.0.jar` from Releases.
2. Put it in the instance's `mods/` folder, **replacing the official Mercury** (same mod id, the
   two cannot coexist).
3. In game, select the original itRP shader pack.

Requirements: Apple Silicon, macOS 15+, Metal 3+, Java 17+, with Iris and Sodium installed.
The jar works with Fabric, NeoForge and Forge — see [Compatibility](#compatibility).

## The two fixes

### 1. A global const whose initializer is not a constant expression

The pattern is a global `const` declaration whose initializer calls a GLSL built-in function (such as `inverse`), which is not a constant expression under the GLSL specification. This repository does not reproduce itRP's shader source; it only describes the pattern.

Desktop drivers on Windows fold this at compile time; glslang refuses it with
`global const initializers must be constant`, so Iris drops the whole pack and falls back to
vanilla rendering.

The fix lives in WineMetalGL's tolerance layer (`src/core/shader/tolerance.{h,cpp}`): a sixth rule
drops the `const` of the offending global declaration, blanks its initializer and assigns it at the
start of `main()`, in declaration order. Only global, single-declarator, non-array declarations are
touched, and inside `#if` groups only the one the compiler names. If the shader still fails to
compile afterwards, the original error is returned unchanged — a broken shader is never produced.

### 2. An image whose declared format has a different component type than the texture

itRP's `colortex8` is RGBA16F, but the two bloom passes that write it declare `rgba16`
(UNORM). WineMetalGL builds the Metal view from the **format the shader declares**; both formats
are 8 bytes per texel, so the size check passes, and the stores then reach the float texture
through an `RGBA16Unorm` view — corrupting the data, with **no GL error at all**.

itRP's auto-exposure metering reads exactly that texture, so it meters garbage and the exposure is
driven far too high: the whole frame is overexposed.

The same RGBA16F texture, measured both ways:

```
declared rgba16 :  err=0x0000   px = -0  2  -1.99902  nan    <- stored as UNORM, read back as bit garbage
declared rgba16f:  err=0x0000   px = 0.5  0.25  0.75  1      <- correct
```

The fix is in `imageView()` (`src/core/texture_storage.mm`): when the declared format and the bound
texture's format differ in component type but have the same texel size, the texture's own format is
used, which is what desktop drivers do. Integer declarations are left alone — texture atomics rely
on them to get the R32 view they need.

## Verifying it works

- Press `F3`: the GPU Driver line should read `4.6 Mercury 0.4.0`, not `4.1 Metal`.
- Search the log for `global const initializers are not constant expressions` — that is this
  build's tolerance rule firing.
- Confirm `logs/latest.log` contains neither `global const initializers must be constant` nor
  `Failed to create shader`.
- If the rule does not fire, check that `WINEMETALGL_STRICT_GLSL` is not set to `1`: it turns
  the whole tolerance layer off, including this rule.

## Known limitations

- The mod id and version are still `mercury` / `0.4.0`, so this jar **cannot be installed alongside
  the official Mercury**.
- The native core is built from WineMetalGL upstream tag `winemetalgl-4.10.0`
  (`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`) plus the fork's three commits. Over the core in
  earlier builds it brings the 4.10.0 fixes: a sharded pipeline cache that no longer takes
  gigabytes of memory, the crash with large resource packs while loading, and tolerance for
  extraneous semicolons. Official Mercury 0.4.0 bundles WineMetalGL 4.8.0; both use driver ABI
  version 1, and the exported symbols are unchanged.
- A new official Mercury release requires a repackage: `fingerprint.txt` inside the jar decides
  which cache directory the core is staged into.

## Building it yourself

The WineMetalGL changes live on the fork branch, so nothing has to be patched by hand:

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.4.0-wmgl4.10.0

cmake -S . -B build/arm64-release -G Ninja -DWMGL_HOST_ONLY=ON \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build build/arm64-release --target winemetalgl_core
```

`scripts/build_dylib.sh` performs the clone, checkout and build in one step, and
`scripts/repack_jar.py` puts the result into the official jar — see [`BUILD.md`](BUILD.md) for
the exact commands, expected hashes and the three entries that differ from the official jar.

Tests:

```sh
cmake -S . -B build/host -G Ninja -DWMGL_HOST_ONLY=ON
cmake --build build/host
build/host/wmgl_host_tests global_const      # the tolerance rule
build/host/wmgl_gpu_tests gpu_image_format_mismatch_write
build/host/wmgl_gpu_tests gpu_subgroup_sum_reduction
```

## License

The patch and the packaging in this repository are **LGPL-3.0-or-later**; see `LICENSE`.
New contributions in this repository: Copyright (c) 2026 IcEcReam-Mac-dev, SPDX-License-Identifier:
LGPL-3.0-or-later.

The complete corresponding source is the WineMetalGL fork at tag `macos-compat-0.4.0-wmgl4.10.0` (three
commits on top of upstream `3e4c7d295e4a7bdf700dcff475ed6114a46c5680`), plus upstream Mercury
source at the `v0.4.0` tag (`https://github.com/pparanoiidd/mercury`). A written source offer and
further details are in `NOTICE.md` and `SOURCE-OFFER.md`.
Mercury and WineMetalGL remain the property of their respective authors. iterationRP
and its name belong to its author.

## Disclaimer

This is an unofficial third-party modification. Use at your own risk.
