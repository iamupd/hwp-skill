#!/usr/bin/env python3
"""Extract a reusable style template from a reference HWPX.

Strips the reference's body paragraphs but keeps header.xml (all styles,
fonts, page settings), META-INF, version.xml, and the section's first
<hp:secPr> (page size, margins, master page reference). The result is a
standalone style .hwpx that can be:

  - fed back into clone_style as the reference for any number of contents
  - edited in Hangul (tweak fonts, margins, styles) and re-saved
  - committed to git or shared as a team's "official style" artifact

Usage:
  python analyze_style.py <reference.hwpx> -o <style_template.hwpx>
  python clone_style.py <style_template.hwpx> <content.md> -o <out.hwpx>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _hwpx_io import NS, read_hwpx, write_hwpx, parse_xml, serialize_xml, xpath  # noqa: E402
from clone_style import (  # noqa: E402
    _styles_by_name, _find_body_style, _extract_sec_pr,
    _make_paragraph, _make_run,
)

_HP = NS['hp']


def analyze(reference_path, out_path):
    files = read_hwpx(reference_path)
    hdr = parse_xml(files['Contents/header.xml'])
    sec = parse_xml(files['Contents/section0.xml'])

    styles = _styles_by_name(hdr)
    body_style = _find_body_style(styles)
    base_charpr = body_style.get('charPrIDRef') or '0'

    sec_pr = _extract_sec_pr(sec)

    # Drop all existing paragraphs from the section body.
    for p in list(sec):
        if p.tag == f'{{{_HP}}}p':
            sec.remove(p)

    # Insert a single empty paragraph carrying the section property, so the
    # section isn't structurally empty and the page setup survives.
    ph = _make_paragraph(body_style, runs=[_make_run('', base_charpr)])
    if sec_pr is not None:
        first_run = ph.find(f'{{{_HP}}}run')
        if first_run is not None:
            first_run.insert(0, sec_pr)
    sec.append(ph)

    files['Contents/section0.xml'] = serialize_xml(sec)
    write_hwpx(out_path, files)

    return {
        'body_style_id': body_style.get('id'),
        'heading_styles_found': sorted({
            name for name in styles
            if name.startswith(('제목', '개요', 'Heading', 'Outline'))
        }),
        'sec_pr_preserved': sec_pr is not None,
    }


def main():
    ap = argparse.ArgumentParser(description='Extract a reusable style template from a reference HWPX')
    ap.add_argument('reference', help='reference .hwpx whose style to extract')
    ap.add_argument('-o', '--out', required=True, help='output .hwpx (style template)')
    args = ap.parse_args()

    report = analyze(args.reference, args.out)
    print(f'wrote: {args.out}')
    print(f'  body style id: {report["body_style_id"]}')
    print(f'  heading styles detected: {report["heading_styles_found"]}')
    print(f'  section <hp:secPr> preserved: {report["sec_pr_preserved"]}')
    print('')
    print('next: python skill/scripts/clone_style.py '
          f'"{args.out}" <content.md> -o <out.hwpx>')
    return 0


if __name__ == '__main__':
    sys.exit(main())
