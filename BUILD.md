# Building from Source

**English** | [简体中文](BUILD.zh-CN.md)

Everything the release jar is made from is public: the official Mercury 0.5.0 release and the
WineMetalGL fork tag `macos-compat-0.5.0-wmgl4.10.0`.

## Inputs

| Input | Value |
|---|---|
| Official jar | `mercury-0.5.0.jar` — 5,979,464 bytes, SHA-256 `0a6c3cbc2e4ef30f64a91c9f564f324727a7d6aac6886353e994aae416486532` (from <https://github.com/pparanoiidd/mercury/releases/tag/v0.5.0>) |
| Core source | WineMetalGL fork tag `macos-compat-0.5.0-wmgl4.10.0` (branch `fix/macos-shader-compat`, three commits on top of `3e4c7d295e4a7bdf700dcff475ed6114a46c5680`) |
| Built core | `libwinemetalgl.dylib` — 15,318,024 bytes, SHA-256 `515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c` |
| `fingerprint.txt` | `515fd8375a7cddeb` — first 16 hex digits of the core's SHA-256, followed by a newline |
| Modification notice | `packaging/MODIFIED-NOTICE.txt`, inserted as `META-INF/MODIFIED-NOTICE.txt` |

## Requirements

- An Apple Silicon Mac (arm64) running macOS 15 or later
- Xcode Command Line Tools (`clang`, `make`, `codesign`, …)
- CMake and Ninja
- Python 3.9 or later (only the standard library is used)

## Steps

1. Build the core and check its hash:

   ```sh
   ./scripts/build_dylib.sh
   # dylib      : <repo>/build/WineMetalGL/build/arm64-release/libwinemetalgl.dylib
   # sha256     : 515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c
   # fingerprint: 515fd8375a7cddeb
   ```

   A different compiler version can produce a different dylib hash. That is fine: `fingerprint.txt`
   is derived from whatever dylib you built, so the repacked jar stages that core into a cache
   directory matching it.

2. Repack the jar:

   ```sh
   python3 scripts/repack_jar.py \
     --official-jar /path/to/mercury-0.5.0.jar \
     --dylib build/WineMetalGL/build/arm64-release/libwinemetalgl.dylib \
     --notice packaging/MODIFIED-NOTICE.txt \
     --out dist/Mercury-ITRP-macOS-fix-0.5.0.jar
   ```

   The script checks the result against the official jar and refuses to finish unless the only
   differences are the three expected entries. With the inputs above it prints:

   ```text
   dylib sha256       : 515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c
   fingerprint.txt    : 515fd8375a7cddeb
   output size        : 6203681
   output sha256      : ce4817c036c4aba660c9a4546dcdaefdbe592876097acc4b78323d7b77cff6ed
   verified           : 3 entries differ from the official jar
                        (natives/macos-arm64/fingerprint.txt,
                         natives/macos-arm64/libwinemetalgl.dylib,
                         added META-INF/MODIFIED-NOTICE.txt)
   ```

## Release artifact

`Mercury-ITRP-macOS-fix-0.5.0.jar` — 6,203,681 bytes,
SHA-256 `ce4817c036c4aba660c9a4546dcdaefdbe592876097acc4b78323d7b77cff6ed`.

Compared with the official `mercury-0.5.0.jar`, exactly three entries differ:

| Entry | Change |
|---|---|
| `natives/macos-arm64/libwinemetalgl.dylib` | replaced with the patched core |
| `natives/macos-arm64/fingerprint.txt` | `515fd8375a7cddeb` (official: `322cfe8010885bcd`) |
| `META-INF/MODIFIED-NOTICE.txt` | added |

The jar's own notice (`META-INF/MODIFIED-NOTICE.txt`) points to the fork tag and to this
repository, matching `NOTICE.md`.

Check it yourself:

```sh
python3 - <<'PY'
import zipfile
a = zipfile.ZipFile("mercury-0.5.0.jar")
b = zipfile.ZipFile("Mercury-ITRP-macOS-fix-0.5.0.jar")
print("added  :", sorted(set(b.namelist()) - set(a.namelist())))
print("removed:", sorted(set(a.namelist()) - set(b.namelist())))
print("changed:", sorted(n for n in a.namelist()
                       if n in b.namelist() and a.read(n) != b.read(n)))
PY
```
