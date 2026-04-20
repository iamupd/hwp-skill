#!/usr/bin/env python3
"""Fill a HWPX template by substituting {{var}} placeholders.

Reads a template .hwpx, walks every <hp:t> text node in every section, and
replaces {{key}} tokens with values from a JSON file (or repeated --var).
The filled document is written to a new .hwpx file with the mimetype entry
kept STORED and the original namespace declarations preserved.

Placeholder syntax (v0.1):
  {{key}}             — simple substitution, value is str-ified
Placeholders are matched greedily per text node. If a token is split across
multiple runs by the Hangul editor, it will not be matched; the user is
expected to author the template by typing each token in a single keystroke.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _hwpx_io import (  # noqa: E402
    NS, read_hwpx, write_hwpx, parse_xml, serialize_xml, xpath,
)

TOKEN_RE = re.compile(r'\{\{\s*([a-zA-Z_][\w.-]*)\s*\}\}')


def _paragraph_of(node):
    """Walk up until we reach the containing <hp:p>, or None."""
    p_tag = f'{{{NS["hp"]}}}p'
    cur = node.getparent()
    while cur is not None and cur.tag != p_tag:
        cur = cur.getparent()
    return cur


def _invalidate_linesegs(para) -> None:
    """Drop cached <hp:lineseg> children so the viewer re-lays out the paragraph."""
    if para is None:
        return
    for lsa in xpath(para, 'hp:linesegarray'):
        for seg in list(lsa):
            lsa.remove(seg)


def _substitute(text: str, vars: dict[str, str]) -> tuple[str, list[str]]:
    missing: list[str] = []

    def repl(m: re.Match) -> str:
        key = m.group(1)
        if key not in vars:
            missing.append(key)
            return m.group(0)
        return str(vars[key])

    return TOKEN_RE.sub(repl, text), missing


def fill(template_path: str | Path, out_path: str | Path, vars: dict[str, str]) -> dict:
    files = read_hwpx(template_path)
    report = {'substituted': 0, 'missing': set(), 'remaining': 0, 'sections': 0}

    for name in list(files):
        if not (name.startswith('Contents/section') and name.endswith('.xml')):
            continue
        report['sections'] += 1
        root = parse_xml(files[name])
        dirty_paragraphs = set()
        for t in xpath(root, '//hp:t'):
            if not t.text:
                continue
            if '{{' not in t.text:
                continue
            new_text, missing = _substitute(t.text, vars)
            if missing:
                report['missing'].update(missing)
            if new_text != t.text:
                report['substituted'] += len(TOKEN_RE.findall(t.text)) - len(missing)
                t.text = new_text
                para = _paragraph_of(t)
                if para is not None:
                    dirty_paragraphs.add(id(para))
                    _invalidate_linesegs(para)
            if TOKEN_RE.search(new_text):
                report['remaining'] += len(TOKEN_RE.findall(new_text))
        report.setdefault('paragraphs_invalidated', 0)
        report['paragraphs_invalidated'] += len(dirty_paragraphs)
        files[name] = serialize_xml(root)

    write_hwpx(out_path, files)
    report['missing'] = sorted(report['missing'])
    return report


def _collect_vars(args) -> dict[str, str]:
    vars: dict[str, str] = {}
    if args.vars_json:
        data = json.loads(Path(args.vars_json).read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise SystemExit('vars JSON must be an object (dict)')
        vars.update({str(k): str(v) for k, v in data.items()})
    for kv in args.var or []:
        if '=' not in kv:
            raise SystemExit(f'--var expects key=value, got: {kv!r}')
        k, _, v = kv.partition('=')
        vars[k.strip()] = v
    return vars


def main() -> int:
    ap = argparse.ArgumentParser(description='Fill a HWPX template using {{var}} substitution')
    ap.add_argument('template', help='template .hwpx path')
    ap.add_argument('-o', '--out', required=True, help='output .hwpx path')
    ap.add_argument('--vars-json', help='JSON file of {key: value} variables')
    ap.add_argument('--var', action='append',
                    help='repeatable key=value (overrides --vars-json)')
    args = ap.parse_args()

    vars = _collect_vars(args)
    if not vars:
        print('warning: no variables provided', file=sys.stderr)

    report = fill(args.template, args.out, vars)
    print(f'wrote: {args.out}')
    print(f'  sections scanned: {report["sections"]}')
    print(f'  tokens remaining: {report["remaining"]}')
    if report['missing']:
        print(f'  missing variables: {report["missing"]}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
