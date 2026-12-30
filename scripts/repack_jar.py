#!/usr/bin/env python3
"""Repack the official Mercury 0.4.0 jar with the patched WineMetalGL core.

Compared with the official jar, the output differs in exactly three entries:

  natives/macos-arm64/libwinemetalgl.dylib   replaced with --dylib
  natives/macos-arm64/fingerprint.txt        first 16 hex chars of the new dylib SHA-256
  META-INF/MODIFIED-NOTICE.txt               added from --notice

Every other entry is copied unchanged and in its original order.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

DYLIB = "natives/macos-arm64/libwinemetalgl.dylib"
FINGERPRINT = "natives/macos-arm64/fingerprint.txt"
NOTICE = "META-INF/MODIFIED-NOTICE.txt"

# Fixed timestamp for entries absent from the official jar, so the output
# depends only on the inputs (not on when the script runs).
NEW_ENTRY_TIME = (2026, 12, 28, 0, 0, 0)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clone_info(src: zipfile.ZipInfo) -> zipfile.ZipInfo:
    """Copy a ZipInfo with clean flags (no data-descriptor bit, no extras)."""
    dst = zipfile.ZipInfo(src.filename, src.date_time)
    if src.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        dst.compress_type = src.compress_type
    else:
        dst.compress_type = zipfile.ZIP_DEFLATED
    dst.external_attr = src.external_attr
    dst.internal_attr = src.internal_attr
    dst.create_system = src.create_system
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--official-jar", required=True, type=Path,
                    help="unmodified mercury-0.4.0.jar from the Mercury release")
    ap.add_argument("--dylib", required=True, type=Path,
                    help="libwinemetalgl.dylib built by scripts/build_dylib.sh")
    ap.add_argument("--notice", required=True, type=Path,
                    help="packaging/MODIFIED-NOTICE.txt")
    ap.add_argument("--out", required=True, type=Path, help="output jar")
    args = ap.parse_args()

    dylib = args.dylib.read_bytes()
    # Same layout as the official file: 16 lowercase hex digits and a newline.
    fingerprint = (sha256_bytes(dylib)[:16] + "\n").encode("ascii")
    notice = args.notice.read_bytes()
    replacements = {DYLIB: dylib, FINGERPRINT: fingerprint}

    with zipfile.ZipFile(args.official_jar) as zin:
        names = set(zin.namelist())
        missing = [n for n in replacements if n not in names]
        if missing:
            sys.exit("error: official jar is missing: " + ", ".join(missing))
        if NOTICE in names:
            sys.exit(f"error: official jar already contains {NOTICE}")

        args.out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.out, "w") as zout:
            for item in zin.infolist():
                if item.is_dir():
                    zout.writestr(clone_info(item), b"")
                    continue
                data = replacements.get(item.filename)
                if data is None:
                    data = zin.read(item)
                zout.writestr(clone_info(item), data)

            zi = zipfile.ZipInfo(NOTICE, NEW_ENTRY_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, notice)

    # Independent check of the result against the official jar.
    with zipfile.ZipFile(args.official_jar) as a, zipfile.ZipFile(args.out) as b:
        an, bn = a.namelist(), b.namelist()
        added = [n for n in bn if n not in an]
        removed = [n for n in an if n not in bn]
        changed = sorted(n for n in an if n in bn and a.read(n) != b.read(n))
        if added != [NOTICE] or removed or changed != sorted(replacements):
            sys.exit(
                "error: unexpected difference from the official jar: "
                f"added={added} removed={removed} changed={changed}"
            )

    out_bytes = args.out.read_bytes()
    print(f"dylib sha256       : {sha256_bytes(dylib)}")
    print(f"fingerprint.txt    : {fingerprint.decode().strip()}")
    print(f"official jar       : {args.official_jar}")
    print(f"output jar         : {args.out}")
    print(f"output size        : {len(out_bytes)}")
    print(f"output sha256      : {sha256_bytes(out_bytes)}")
    print("verified           : 3 entries differ from the official jar "
          f"({', '.join(changed)}, added {NOTICE})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
