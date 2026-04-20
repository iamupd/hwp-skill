#!/usr/bin/env python3
"""Strip personally identifying metadata from an HWPX file in-place.

Replaces creator/lastsaveby/date fields in Contents/content.hpf and
application/buildNumber info in version.xml with neutral placeholders.
The document body (Contents/section0.xml) is left untouched.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _hwpx_io import read_hwpx, write_hwpx  # noqa: E402


NEUTRAL = {
    "creator":     "rhwp-skill",
    "lastsaveby":  "rhwp-skill",
    "date":        "2026-04-20",
}
NEUTRAL_ISO = "2026-04-20T00:00:00Z"


def _sub_meta(hpf: bytes, name: str, value: str) -> bytes:
    pattern = (
        rb'(<opf:meta name="' + name.encode() + rb'"[^>]*?>)[^<]*'
    )
    return re.sub(pattern, lambda m: m.group(1) + value.encode("utf-8"), hpf)


def anonymize(path: Path) -> None:
    files = read_hwpx(path)
    hpf = files.get("Contents/content.hpf", b"")
    for k, v in NEUTRAL.items():
        hpf = _sub_meta(hpf, k, v)
    hpf = _sub_meta(hpf, "CreatedDate", NEUTRAL_ISO)
    hpf = _sub_meta(hpf, "ModifiedDate", NEUTRAL_ISO)
    files["Contents/content.hpf"] = hpf

    ver = files.get("version.xml", b"")
    ver = re.sub(
        rb'application="[^"]*"', b'application="rhwp-skill"', ver,
    )
    ver = re.sub(
        rb'appVersion="[^"]*"', b'appVersion="0.1.0"', ver,
    )
    files["version.xml"] = ver

    write_hwpx(path, files)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        anonymize(Path(p))
        print(f"anonymized: {p}")
