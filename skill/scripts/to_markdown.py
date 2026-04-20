#!/usr/bin/env python3
"""HWPX → Markdown converter.

Parses OWPML (KS X 6101) directly via lxml. Maps paragraph heading types
(OUTLINE, BULLET, NONE) to Markdown headings / bullet lists, emits tables
as GFM pipe tables, and preserves bold/italic inline runs.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _hwpx_io import read_hwpx, parse_xml, xpath, NS  # noqa: E402

_HWP_HELPER = Path(__file__).parent / '_hwp_extract.mjs'


def _convert_hwp(path: Path) -> str:
    """Delegate to the Node helper that uses @rhwp/core."""
    node = shutil.which('node')
    if not node:
        raise SystemExit(
            'error: .hwp support requires Node.js (not found on PATH). '
            'Install Node 20+ or convert the file to .hwpx first.'
        )
    res = subprocess.run(
        [node, str(_HWP_HELPER), str(path)],
        capture_output=True, text=True,
        encoding='utf-8', errors='replace',
    )
    if res.returncode != 0:
        raise SystemExit(f'hwp extraction failed ({res.returncode}):\n{res.stderr}')
    return res.stdout


def _style_index(header_root):
    """paraPr id → (heading_type, level)."""
    out: dict[str, tuple[str, int]] = {}
    for pp in xpath(header_root, '//hh:paraProperties/hh:paraPr'):
        h = pp.find('hh:heading', NS)
        if h is not None:
            out[pp.get('id')] = (h.get('type') or 'NONE', int(h.get('level') or '0'))
        else:
            out[pp.get('id')] = ('NONE', 0)
    return out


def _charpr_index(header_root):
    """charPr id → {bold, italic}."""
    out: dict[str, dict[str, bool]] = {}
    for cp in xpath(header_root, '//hh:charProperties/hh:charPr'):
        out[cp.get('id')] = {
            'bold':   cp.find('hh:bold', NS) is not None,
            'italic': cp.find('hh:italic', NS) is not None,
        }
    return out


def _escape_inline(text: str) -> str:
    # Escape only characters that would break Markdown inline parsing.
    # Keep text round-trippable; we prefer readability over strict safety.
    return text.replace('|', r'\|')


def _render_run(run, charpr_idx) -> str:
    fmt = charpr_idx.get(run.get('charPrIDRef', ''), {})
    parts = []
    for t in xpath(run, 'hp:t'):
        txt = ''.join(t.itertext())
        if not txt:
            continue
        txt = _escape_inline(txt)
        if fmt.get('bold') and fmt.get('italic'):
            parts.append(f'***{txt}***')
        elif fmt.get('bold'):
            parts.append(f'**{txt}**')
        elif fmt.get('italic'):
            parts.append(f'*{txt}*')
        else:
            parts.append(txt)
    return ''.join(parts)


def _render_paragraph_inline(p, charpr_idx) -> str:
    """Text-only content, joining direct-child runs."""
    return ''.join(_render_run(r, charpr_idx) for r in xpath(p, 'hp:run')).strip()


def _render_table(tbl, charpr_idx) -> str:
    lines = []
    rows = xpath(tbl, 'hp:tr')
    for i, tr in enumerate(rows):
        cells = []
        for tc in xpath(tr, 'hp:tc'):
            inner = [_render_paragraph_inline(pp, charpr_idx)
                     for pp in xpath(tc, './/hp:p')]
            cell = ' '.join(s for s in inner if s).replace('\n', ' ')
            cells.append(cell)
        lines.append('| ' + ' | '.join(cells) + ' |')
        if i == 0:
            lines.append('| ' + ' | '.join('---' for _ in cells) + ' |')
    return '\n'.join(lines)


def convert(hwpx_path: str | Path) -> str:
    path = Path(hwpx_path)
    if path.suffix.lower() == '.hwp':
        return _convert_hwp(path)
    files = read_hwpx(path)
    hdr = parse_xml(files['Contents/header.xml'])
    style_idx = _style_index(hdr)
    charpr_idx = _charpr_index(hdr)

    out: list[str] = []
    section_names = sorted(
        n for n in files
        if n.startswith('Contents/section') and n.endswith('.xml')
    )
    for sname in section_names:
        sec = parse_xml(files[sname])
        for p in sec.findall('hp:p', NS):
            heading_type, level = style_idx.get(p.get('paraPrIDRef', '0'), ('NONE', 0))
            tbls = xpath(p, './/hp:tbl')
            inline = _render_paragraph_inline(p, charpr_idx)

            if tbls:
                if inline:
                    out.append(inline)
                for tbl in tbls:
                    out.append('')
                    out.append(_render_table(tbl, charpr_idx))
                    out.append('')
                continue

            if not inline:
                out.append('')
                continue

            if heading_type == 'OUTLINE':
                out.append('#' * (level + 1) + ' ' + inline)
            elif heading_type == 'BULLET':
                out.append('- ' + inline)
            else:
                out.append(inline)

    # Collapse consecutive blank lines.
    collapsed: list[str] = []
    prev_blank = False
    for line in out:
        if line == '':
            if not prev_blank:
                collapsed.append('')
            prev_blank = True
        else:
            collapsed.append(line)
            prev_blank = False
    return '\n'.join(collapsed).strip() + '\n'


def main() -> int:
    ap = argparse.ArgumentParser(description='Convert HWPX to Markdown')
    ap.add_argument('input', help='.hwpx file path')
    ap.add_argument('-o', '--out', help='output .md (default: stdout)')
    args = ap.parse_args()

    ext = Path(args.input).suffix.lower()
    if ext not in ('.hwpx', '.hwp'):
        print(f'error: not a .hwp or .hwpx file: {args.input}', file=sys.stderr)
        return 2

    md = convert(args.input)
    if args.out:
        Path(args.out).write_text(md, encoding='utf-8')
        print(f'wrote: {args.out}', file=sys.stderr)
    else:
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass
        sys.stdout.write(md)
    return 0


if __name__ == '__main__':
    sys.exit(main())
