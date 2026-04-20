#!/usr/bin/env python3
"""Convert a Markdown (or plain text) file to HWPX.

Strategy (v0.1): template-based substitution.

The input is split into a title (first level-1 heading, if any) and a body
(the remaining text). These populate the {{title}} and {{body}} placeholders
in a template HWPX. Headings/lists/tables in the body are passed through as
Markdown-style text — structural OWPML conversion is deferred to v2.

Extra placeholders such as {{date}} or {{author}} may be provided via
--var key=value and will be filled using the same mechanism as
fill_template.py.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fill_template import fill  # noqa: E402

DEFAULT_TEMPLATE = Path(__file__).parent.parent / 'assets' / 'templates' / 'report.hwpx'


def split_title_body(md: str) -> tuple[str, str]:
    lines = md.splitlines()
    title = ''
    body_start = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith('# '):
            title = stripped[2:].strip()
            body_start = i + 1
            break
        body_start = i
        break
    body = '\n'.join(lines[body_start:]).strip()
    return title, body


def main() -> int:
    ap = argparse.ArgumentParser(description='Convert Markdown/TXT to HWPX')
    ap.add_argument('input', help='input .md or .txt path (use - for stdin)')
    ap.add_argument('-o', '--out', required=True, help='output .hwpx path')
    ap.add_argument('--template', default=str(DEFAULT_TEMPLATE),
                    help=f'template .hwpx (default: {DEFAULT_TEMPLATE.name})')
    ap.add_argument('--title', help='override extracted title')
    ap.add_argument('--var', action='append',
                    help='extra placeholder as key=value (repeatable)')
    args = ap.parse_args()

    if args.input == '-':
        md = sys.stdin.read()
    else:
        md = Path(args.input).read_text(encoding='utf-8')

    title, body = split_title_body(md)
    if args.title:
        title = args.title

    vars = {
        'title': title or Path(args.input).stem if args.input != '-' else title,
        'body': body,
        'date': _dt.date.today().isoformat(),
        'author': '',
    }
    for kv in args.var or []:
        if '=' not in kv:
            raise SystemExit(f'--var expects key=value, got: {kv!r}')
        k, _, v = kv.partition('=')
        vars[k.strip()] = v

    report = fill(args.template, args.out, vars)
    print(f'wrote: {args.out}')
    print(f'  title: {vars["title"]!r}')
    print(f'  body chars: {len(vars["body"])}')
    if report['missing']:
        print(f'  note: template had no slot for: {report["missing"]}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
