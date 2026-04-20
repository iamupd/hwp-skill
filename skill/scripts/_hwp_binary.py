#!/usr/bin/env python3
"""Legacy HWP 5.x (OLE/CFB binary) text extractor — dependency-free.

This module is a near-verbatim port of the parser originally developed as
`iamupd/hwp-extractor` (MIT). It scans the OLE stream for UTF-16LE text
blocks and applies structural heuristics to output Markdown. HWP's binary
format exposes little structural information, so expect headings, tables,
and lists to be approximate; the HWPX path in `to_markdown.py` gives
higher fidelity and should be preferred when the user can re-save as
`.hwpx` in Hangul.

Known limits (from the source project):
- images / shapes with embedded text
- encrypted documents
- MathML-based equations
- some header/footer fragments
"""

from __future__ import annotations

import os
import re
import struct
import sys

OLE_SIGNATURE = b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'

_ALLOWED_SINGLES = frozenset((
    0x00B7, 0x2019, 0x2018, 0x201C, 0x201D,
    0x2022, 0x25A0, 0x25CF, 0x2665,
    0x3000, 0x3001, 0x3002,
    0xFF01, 0xFF08, 0xFF09, 0xFF1A,
    0x0028, 0x0029, 0x002E, 0x003A, 0x002C,
))


def _extract_text_blocks(data: bytes) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    i = 0
    n = len(data) - 1
    while i < n:
        word = struct.unpack_from('<H', data, i)[0]
        if (
            0xAC00 <= word <= 0xD7A3
            or 0x3131 <= word <= 0x318E
            or 0x0020 <= word <= 0x007E
            or word in _ALLOWED_SINGLES
        ):
            current.append(chr(word))
        else:
            if len(current) > 4:
                blocks.append(''.join(current).strip())
            current = []
        i += 2
    if len(current) > 4:
        blocks.append(''.join(current).strip())
    return blocks


_COMMON_ENDINGS = (
    '이', '가', '은', '는', '을', '를', '의', '에', '로', '와', '과',
    '도', '만', '서', '다', '고', '며', '나', '니', '요', '야',
)


def _is_readable(text: str, threshold: float = 0.6) -> bool:
    if not text:
        return False
    readable = sum(1 for c in text if '\uAC00' <= c <= '\uD7A3' or c.isascii())
    if (readable / len(text)) < threshold:
        return False
    if len(text) >= 4:
        pure_hangul = all('\uAC00' <= c <= '\uD7A3' for c in text)
        if pure_hangul and len(text) >= 5 and not any(text.endswith(e) for e in _COMMON_ENDINGS):
            return False
    return True


def _deduplicate(blocks: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for b in blocks:
        if b not in seen:
            seen.add(b)
            out.append(b)
    return out


def _blocks_to_markdown(blocks: list[str]) -> str:
    lines: list[str] = []
    for block in blocks:
        b = block.strip()
        if not b:
            continue
        if re.match(r'^\d{4}년 \d+월 \d+일', b):
            continue
        if re.match(r'^[1-9Ⅰ-Ⅸ]\. .+', b) and len(b) < 60:
            lines.append(f'\n## {b}\n')
        elif len(b) < 25 and re.match(r'^[가-힣a-zA-Z\s]+$', b):
            lines.append(f'\n### {b}\n')
        elif b.startswith('ㅇ ') or b.startswith('○ '):
            lines.append(f'- {b[2:].strip()}')
        elif b.startswith('* ') or b.startswith('** '):
            lines.append(f'  > {b}')
        elif b.startswith('<') and b.endswith('>') and len(b) < 80:
            lines.append(f'\n**{b[1:-1].strip()}**\n')
        else:
            lines.append(b)
    return '\n'.join(lines)


def extract_hwp(path: str | os.PathLike) -> str:
    """Return a Markdown-ish representation of a .hwp (OLE binary) file."""
    p = os.fspath(path)
    if not os.path.exists(p):
        raise FileNotFoundError(f'not found: {p}')
    with open(p, 'rb') as f:
        data = f.read()
    if data[:8] != OLE_SIGNATURE:
        raise ValueError(
            'not a HWP OLE binary. If this is .hwpx, use to_markdown.py directly.'
        )
    blocks = _extract_text_blocks(data)
    readable = [b for b in blocks if _is_readable(b) and b.strip()]
    unique = _deduplicate(readable)
    korean = [
        b for b in unique
        if any('\uAC00' <= c <= '\uD7A3' for c in b)
        and not re.match(r'^\d{4}년 \d+월 \d+일', b)
    ]
    if not korean:
        return '_텍스트를 추출할 수 없습니다. 이미지 기반 문서이거나 암호화되었을 수 있습니다._\n'
    return _blocks_to_markdown(korean) + '\n'


def main() -> int:
    if len(sys.argv) < 2:
        print('usage: _hwp_binary.py <file.hwp> [-o <out.md>]', file=sys.stderr)
        return 2
    inp = sys.argv[1]
    out = None
    if len(sys.argv) >= 4 and sys.argv[2] == '-o':
        out = sys.argv[3]
    try:
        md = extract_hwp(inp)
    except Exception as e:
        print(f'error: {e}', file=sys.stderr)
        return 1
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(md)
    else:
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass
        sys.stdout.write(md)
    return 0


if __name__ == '__main__':
    sys.exit(main())
