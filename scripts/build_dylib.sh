#!/usr/bin/env bash
# Build libwinemetalgl.dylib from the WineMetalGL fork tag used by this project.
# Requires an Apple Silicon Mac with Xcode Command Line Tools, CMake and Ninja.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FORK_URL="${WMGL_FORK_URL:-https://github.com/IcEcReam-Mac-dev/WineMetalGL.git}"
REF="${WMGL_REF:-macos-compat-0.4.0-wmgl4.10.0}"
SRC_DIR="${WMGL_SRC_DIR:-$ROOT/build/WineMetalGL}"
BUILD_DIR="${WMGL_BUILD_DIR:-$SRC_DIR/build/arm64-release}"

if [ "$(uname -s)" != "Darwin" ] || [ "$(uname -m)" != "arm64" ]; then
  echo "This script must run on an Apple Silicon Mac (found $(uname -s) $(uname -m))." >&2
  exit 1
fi

for tool in git cmake ninja shasum; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing required tool: $tool" >&2
    exit 1
  fi
done

if [ ! -d "$SRC_DIR/.git" ]; then
  mkdir -p "$(dirname "$SRC_DIR")"
  git clone "$FORK_URL" "$SRC_DIR"
fi
git -C "$SRC_DIR" fetch --tags origin
git -C "$SRC_DIR" checkout --detach "$REF"

cmake -S "$SRC_DIR" -B "$BUILD_DIR" -G Ninja -DWMGL_HOST_ONLY=ON \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build "$BUILD_DIR" --target winemetalgl_core

DYLIB="$BUILD_DIR/libwinemetalgl.dylib"
if [ ! -f "$DYLIB" ]; then
  echo "Build finished but $DYLIB was not produced." >&2
  exit 1
fi

HASH="$(shasum -a 256 "$DYLIB" | awk '{print $1}')"
echo "dylib     : $DYLIB"
echo "sha256    : $HASH"
echo "fingerprint: ${HASH:0:16}"
