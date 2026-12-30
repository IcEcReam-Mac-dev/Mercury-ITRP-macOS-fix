# Mercury-ITRP-macOS-fix

**English** | [简体中文](README.zh-CN.md)

Run the official, unmodified **iterationRP (itRP)** shader pack on an **Apple Silicon Mac**. No changes to the shader pack are required.

> Unofficial third-party modification, not affiliated with the Mercury or iterationRP projects. Upstream projects:
> [Mercury](https://github.com/pparanoiidd/mercury) (LGPL-3.0-or-later) and
> [WineMetalGL](https://github.com/metalsharp/WineMetalGL) (LGPL-3.0-or-later).

## Overview

On macOS, official Mercury 0.5.0 fails to compile itRP's shaders and automatically falls back to vanilla rendering. This build is based on official Mercury 0.5.0 and replaces only its native compatibility layer WineMetalGL (which translates OpenGL calls into Metal calls) with a build containing two compatibility fixes. Mercury itself and everything else is unchanged.

| Shader pack | Official Mercury 0.5.0 | This build |
|---|---|---|
| iterationRP 0.8.31 (original zip) | fails to compile, falls back to vanilla rendering | renders correctly |

## Installation

1. Download `Mercury-ITRP-macOS-fix-0.5.0.jar` from [Releases](https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/releases).
2. Place it in the instance's `mods/` directory, **replacing the official Mercury jar** (same mod id — the two cannot coexist).
3. Launch the game and select the original itRP pack in the shader list. The pack itself needs no changes.

Requirements: Apple Silicon, macOS 15+, Metal 3, Java 17+, with **Iris** and **Sodium** installed.

The jar contains front ends for all three loaders — Fabric, NeoForge and Forge — and supports every Minecraft version from 1.21.1 up. See [Compatibility](#compatibility).

## Verification

- Press `F3`: the GPU Driver line should read `4.6 Mercury 0.5.0`, not `4.1 Metal`.
- The log should contain `global const initializers are not constant expressions`, indicating that fix ① has fired.
- `logs/latest.log` should contain neither `global const initializers must be constant` nor `Failed to create shader`.
- If none of the above appears, check that the environment variable `WINEMETALGL_STRICT_GLSL` is not set to `1` (it disables the entire tolerance layer, including fix ①).

## Cause

Mac's graphics API is Metal, while Minecraft's shader pipeline uses OpenGL; WineMetalGL translates between the two. Two constructs in itRP are accepted by Windows desktop drivers but rejected by the stricter compile checks on macOS, so the shader pack fails to load. This build fixes both.

### Fix ①: a global `const` whose initializer is not a constant expression

One global `const` matrix declaration in itRP has an initializer that calls a GLSL built-in function (`inverse`), which is not a constant expression under the GLSL specification. This repository does not reproduce itRP's shader source; it only describes the pattern.

Windows desktop drivers fold the expression at compile time; the stricter compile check on macOS rejects it with `global const initializers must be constant`, so Iris discards the entire pack and falls back to vanilla rendering.

The fix is in WineMetalGL's shader tolerance layer (`src/core/shader/tolerance.{h,cpp}`): before compilation, the offending declaration is rewritten — the `const` is removed and the assignment is moved to the start of `main()` and executed in declaration order. Only global, single-declarator, non-array declarations are processed; inside `#if` groups only the declaration named by the compiler error is processed. If the shader still fails to compile afterwards, the original error is returned unchanged; no invalid shader is produced.

### Fix ②: an image declared with a different component type than the underlying texture

itRP's `colortex8` has a storage format of RGBA16F, but the two bloom shaders that write to it declare `rgba16` (UNORM, normalised integer format). WineMetalGL creates the Metal view using the format declared by the shader: both formats are 8 bytes per texel, so the size check passes, and the written data reaches the float texture through an `RGBA16Unorm` view and is misinterpreted — with no GL error at all.

itRP's auto-exposure metering reads exactly this texture, so the metering values are wrong, the exposure is driven up, and the whole frame is overexposed.

The fix is in `imageView()` (`src/core/texture_storage.mm`): when the declared format and the texture's actual format differ in component type but have the same texel size, the texture's own format is used, matching desktop driver behaviour. Declarations with integer formats are left unchanged, because texture atomics depend on them to obtain the R32 view.

Read-back values for the same RGBA16F texture under both declarations (WineMetalGL test output, not itRP code):

```
declared rgba16 :  err=0x0000   px = -0  2  -1.99902  nan    <- stored as UNORM, read back as invalid data
declared rgba16f:  err=0x0000   px = 0.5  0.25  0.75  1      <- correct
```

### Relationship between the two fixes

- Fix ① only: itRP compiles and loads, but ② causes incorrect auto-exposure; the frame is overexposed
- Fix ② only: rendering is never reached, because ① still fails at compile time and falls back to vanilla
- Both fixes: renders correctly

## Scope of changes

**Changed**: WineMetalGL only. The changes are maintained as three commits on the [`fix/macos-shader-compat`](https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.5.0-wmgl4.10.0) branch (tag `macos-compat-0.5.0-wmgl4.10.0`) of the fork [`IcEcReam-Mac-dev/WineMetalGL`](https://github.com/IcEcReam-Mac-dev/WineMetalGL), covering the two fixes and their tests across five files. To export them as patch files, run `git format-patch 3e4c7d295e4a7bdf700dcff475ed6114a46c5680..macos-compat-0.5.0-wmgl4.10.0` in that fork.

**Unchanged**:

- Mercury's Java code
- the itRP shader pack
- the Minecraft version (any version from 1.21.1 up)
- the WineMetalGL version, still 4.10.0 (the same version as in official Mercury 0.5.0); driver ABI version is still 1 and exported symbols are unchanged

Compared with the official 0.5.0 jar, only three entries differ: the replaced `dylib`, `fingerprint.txt` (which cache directory the core is staged into) and the added `META-INF/MODIFIED-NOTICE.txt`. This repository additionally contains the documentation and build scripts.

## Compatibility

The jar is the official Mercury 0.5.0 universal jar with only the native core replaced and no Minecraft version pinned. **Every Minecraft version from 1.21.1 up** and **all three loaders — Fabric, NeoForge, Forge** — can run iterationRP 0.8.31 (original zip) directly, with no changes to the shader pack:

| Loader | Front end in the jar |
|---|---|
| Fabric | `fabric.mod.json` (Fabric Loader 0.14.0+) |
| NeoForge | `META-INF/mercury-neoforge-mod.jar` |
| Forge | `META-INF/mercury-forge-mod.jar` (Forge 40+) |

Tested on: M4, M6, M5 Pro, M3 Max.

## FAQ

**Can it be installed alongside the official Mercury?** No. Both use mod id `mercury` and version `0.5.0`; the official jar must be removed.

**Does the shader pack need to be modified? Where do I get it?** No. The pack is not included in this repository; obtain it from its author's channels. The verified version is 0.8.31 original zip.

**Does it support Intel Macs?** No. Apple Silicon only (macOS 15+, Metal 3+).

**Still rendering vanilla after installation?** Check in order: whether the official Mercury jar was replaced → whether the launcher is using this instance's `mods/` directory → the exact `global const initializers` message in `logs/latest.log` → whether the environment variable `WINEMETALGL_STRICT_GLSL` is set to `1`.

**Wrong colours or overexposed output?** The known exposure issue is addressed by fix ②; if it still occurs, open an issue with `logs/latest.log` attached.

**What happens when a new official Mercury release comes out?** This repository corresponds to 0.5.0; a new release requires repackaging the same way, as described in [`BUILD.md`](BUILD.md).

## Repository layout

- `README.md` / `README.zh-CN.md`: this document
- `BUILD.md` / `BUILD.zh-CN.md`: full build and repackage commands, expected hashes
- `NOTICE*.md` / `SOURCE-OFFER*.md`: license notices and source offer
- `scripts/`, `packaging/`: scripts to build the dylib and repack the official jar

## Building from source

The WineMetalGL changes are on the fork branch; no manual patching is required:

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.5.0-wmgl4.10.0

cmake -S . -B build/arm64-release -G Ninja -DWMGL_HOST_ONLY=ON \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build build/arm64-release --target winemetalgl_core
```

`scripts/build_dylib.sh` performs the clone, checkout and build in one step; `scripts/repack_jar.py` places the result into the official jar. See [`BUILD.md`](BUILD.md) for the full commands, expected hashes and the three entries that differ from the official jar.

Tests:

```sh
cmake -S . -B build/host -G Ninja -DWMGL_HOST_ONLY=ON
cmake --build build/host
build/host/wmgl_host_tests global_const      # the tolerance rule
build/host/wmgl_gpu_tests gpu_image_format_mismatch_write
build/host/wmgl_gpu_tests gpu_subgroup_sum_reduction
```

## Known limitations

- The mod id and version are still `mercury` / `0.5.0`, so this jar **cannot be installed alongside the official Mercury**.
- The native core is WineMetalGL 4.10.0 (`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`, the same version as in official Mercury 0.5.0) plus three commits from this fork (the two fixes and their tests). Apart from these two fixes it is identical to official 0.5.0; driver ABI version is still 1 and exported symbols are unchanged.
- A new official Mercury release requires repackaging: `fingerprint.txt` inside the jar determines which cache directory the core is staged into.

## License

The patch and the packaging in this repository are **LGPL-3.0-or-later**; see `LICENSE`.
New contributions in this repository: Copyright (c) 2026 IcEcReam-Mac-dev, SPDX-License-Identifier: LGPL-3.0-or-later.

The complete corresponding source is the WineMetalGL fork at tag `macos-compat-0.5.0-wmgl4.10.0` (three commits on top of upstream `3e4c7d295e4a7bdf700dcff475ed6114a46c5680`), plus upstream Mercury source at the `v0.5.0` tag (`https://github.com/pparanoiidd/mercury`). A written source offer and further details are in `NOTICE.md` and `SOURCE-OFFER.md`.
Mercury and WineMetalGL remain the property of their respective authors. iterationRP and its name belong to its author.

## Disclaimer

This is an unofficial third-party modification. Use at your own risk.
