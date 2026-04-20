#!/usr/bin/env python3
"""Clone the style of a reference HWPX and reapply it to your own Markdown.

The reference document contributes: page layout, fonts, all paragraph and
character styles, bullet list paragraph properties, border fills. The user's
Markdown contributes the actual content (headings, paragraphs, bullet lists,
bold/italic). The output is a fresh HWPX that looks like the reference but
contains your text.

v0.1 scope:
  ✓ headings (H1..H6 -> "제목 N" / "개요 N" / closest match)
  ✓ body paragraphs ("바탕글" / "본문" / first available)
  ✓ bullet lists (reference's paraPr with heading type=BULLET)
  ✓ inline **bold** and *italic* (new charPr variants are injected)
  ✗ tables, images, equations, footnotes — flattened to plain text
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

from lxml import etree
from markdown_it import MarkdownIt

sys.path.insert(0, str(Path(__file__).parent))
from _hwpx_io import (  # noqa: E402
    NS, read_hwpx, write_hwpx, parse_xml, serialize_xml, xpath,
)

_HP = NS['hp']
_HH = NS['hh']

HEADING_NAME_CANDIDATES = (
    lambda n: [f'제목 {n}', f'Heading {n}', f'개요 {n}', f'Outline {n}']
)
BODY_NAME_CANDIDATES = ['바탕글', '본문', 'Normal', 'Body']


def _styles_by_name(hdr: etree._Element) -> dict[str, etree._Element]:
    return {s.get('name'): s for s in xpath(hdr, '//hh:styles/hh:style')}


def _find_heading_style(styles_by_name, level):
    for name in HEADING_NAME_CANDIDATES(level):
        if name in styles_by_name:
            return styles_by_name[name]
    return None


def _find_body_style(styles_by_name):
    for name in BODY_NAME_CANDIDATES:
        if name in styles_by_name:
            return styles_by_name[name]
    return next(iter(styles_by_name.values()))


def _find_bullet_parapr_id(hdr):
    for pp in xpath(hdr, '//hh:paraProperties/hh:paraPr'):
        h = pp.find('hh:heading', NS)
        if h is not None and h.get('type') == 'BULLET':
            return pp.get('id')
    return None


def _ensure_charpr_variants(hdr, base_charpr_id):
    """Create bold/italic/both charPr variants based on the body charPr.

    Returns a dict {(bold, italic): charPrIDRef}.
    """
    char_props = xpath(hdr, '//hh:charProperties')[0]
    existing = {cp.get('id'): cp for cp in xpath(char_props, 'hh:charPr')}
    base = existing.get(base_charpr_id)
    if base is None:
        base = next(iter(existing.values()))
    next_id = max(int(i) for i in existing) + 1
    out = {(False, False): base.get('id')}
    for bold, italic in [(True, False), (False, True), (True, True)]:
        new = copy.deepcopy(base)
        new.set('id', str(next_id))
        for tag in ('bold', 'italic'):
            for e in new.findall(f'hh:{tag}', NS):
                new.remove(e)
        if bold:
            etree.SubElement(new, f'{{{_HH}}}bold')
        if italic:
            etree.SubElement(new, f'{{{_HH}}}italic')
        char_props.append(new)
        out[(bold, italic)] = str(next_id)
        next_id += 1
    if char_props.get('itemCnt'):
        char_props.set('itemCnt', str(len(xpath(char_props, 'hh:charPr'))))
    return out


def _extract_sec_pr(section_root):
    first_p = section_root.find(f'{{{_HP}}}p')
    if first_p is None:
        return None
    first_run = first_p.find(f'{{{_HP}}}run')
    if first_run is None:
        return None
    sp = first_run.find(f'{{{_HP}}}secPr')
    return copy.deepcopy(sp) if sp is not None else None


def _make_run(text, charpr_id):
    run = etree.Element(f'{{{_HP}}}run', charPrIDRef=str(charpr_id))
    t = etree.SubElement(run, f'{{{_HP}}}t')
    t.text = text
    return run


def _make_paragraph(style, para_pr_id=None, runs=None):
    p = etree.Element(
        f'{{{_HP}}}p',
        id='0',
        paraPrIDRef=str(para_pr_id or style.get('paraPrIDRef') or '0'),
        styleIDRef=str(style.get('id')),
        pageBreak='0', columnBreak='0', merged='0',
    )
    for r in (runs or []):
        p.append(r)
    if not runs:
        p.append(_make_run('', str(style.get('charPrIDRef') or '0')))
    etree.SubElement(p, f'{{{_HP}}}linesegarray')
    return p


def _inline_to_runs(children, charpr_map):
    runs = []
    bold = italic = False
    for c in children or []:
        if c.type == 'strong_open':
            bold = True
        elif c.type == 'strong_close':
            bold = False
        elif c.type == 'em_open':
            italic = True
        elif c.type == 'em_close':
            italic = False
        elif c.type == 'text' and c.content:
            runs.append(_make_run(c.content, charpr_map[(bold, italic)]))
        elif c.type == 'code_inline' and c.content:
            runs.append(_make_run(c.content, charpr_map[(False, False)]))
        elif c.type == 'softbreak':
            if runs:
                t = runs[-1].find(f'{{{_HP}}}t')
                t.text = (t.text or '') + ' '
    return runs


def _build_paragraphs(tokens, heading_styles, body_style,
                     bullet_parapr, charpr_map):
    out = []
    flat = tokens
    i = 0
    list_depth = 0
    warnings: list[str] = []
    while i < len(flat):
        tok = flat[i]
        if tok.type == 'heading_open':
            level = int(tok.tag[1:])
            inline = flat[i + 1]
            style = heading_styles.get(level, body_style)
            out.append(_make_paragraph(style, runs=_inline_to_runs(inline.children, charpr_map)))
            i += 3
        elif tok.type == 'paragraph_open':
            inline = flat[i + 1]
            runs = _inline_to_runs(inline.children, charpr_map)
            if list_depth > 0 and bullet_parapr is not None:
                out.append(_make_paragraph(body_style, para_pr_id=bullet_parapr, runs=runs))
            else:
                out.append(_make_paragraph(body_style, runs=runs))
            i += 3
        elif tok.type == 'bullet_list_open':
            list_depth += 1
            i += 1
        elif tok.type == 'bullet_list_close':
            list_depth = max(0, list_depth - 1)
            i += 1
        elif tok.type == 'ordered_list_open':
            list_depth += 1
            i += 1
        elif tok.type == 'ordered_list_close':
            list_depth = max(0, list_depth - 1)
            i += 1
        elif tok.type in ('list_item_open', 'list_item_close', 'hr'):
            i += 1
        elif tok.type == 'fence':
            runs = [_make_run(tok.content.rstrip(), charpr_map[(False, False)])]
            out.append(_make_paragraph(body_style, runs=runs))
            i += 1
        elif tok.type == 'table_open':
            warnings.append('tables are flattened to plain text in v0.1')
            i += 1
        elif tok.type == 'blockquote_open':
            i += 1
        elif tok.type == 'blockquote_close':
            i += 1
        else:
            i += 1
    return out, warnings


def _update_metadata(hpf_bytes, meta):
    import re
    for k, v in meta.items():
        pat = rb'(<opf:meta name="' + k.encode() + rb'"[^>]*?>)[^<]*'
        hpf_bytes = re.sub(pat, lambda m: m.group(1) + v.encode('utf-8'), hpf_bytes)
    return hpf_bytes


def clone(reference_path, md_text, out_path, meta=None):
    files = read_hwpx(reference_path)
    hdr = parse_xml(files['Contents/header.xml'])
    sec = parse_xml(files['Contents/section0.xml'])

    styles = _styles_by_name(hdr)
    body_style = _find_body_style(styles)
    heading_styles = {
        lvl: s for lvl in range(1, 7)
        if (s := _find_heading_style(styles, lvl)) is not None
    }
    bullet_parapr = _find_bullet_parapr_id(hdr)
    base_charpr = body_style.get('charPrIDRef') or '0'
    charpr_map = _ensure_charpr_variants(hdr, base_charpr)
    sec_pr = _extract_sec_pr(sec)

    md = MarkdownIt('commonmark', {'breaks': False, 'html': False}).enable('table')
    tokens = md.parse(md_text)
    paragraphs, warnings = _build_paragraphs(
        tokens, heading_styles, body_style, bullet_parapr, charpr_map,
    )
    if not paragraphs:
        paragraphs = [_make_paragraph(body_style, runs=[_make_run('', charpr_map[(False, False)])])]

    if sec_pr is not None:
        first = paragraphs[0]
        first_run = first.find(f'{{{_HP}}}run')
        if first_run is not None:
            first_run.insert(0, sec_pr)

    for p in list(sec):
        if p.tag == f'{{{_HP}}}p':
            sec.remove(p)
    for p in paragraphs:
        sec.append(p)

    files['Contents/header.xml'] = serialize_xml(hdr)
    files['Contents/section0.xml'] = serialize_xml(sec)

    if meta:
        files['Contents/content.hpf'] = _update_metadata(files['Contents/content.hpf'], meta)

    write_hwpx(out_path, files)
    return {
        'body_style_id':    body_style.get('id'),
        'heading_style_ids': {k: v.get('id') for k, v in heading_styles.items()},
        'bullet_parapr':    bullet_parapr,
        'charpr_variants':  charpr_map,
        'paragraph_count':  len(paragraphs),
        'warnings':         warnings,
    }


def main():
    ap = argparse.ArgumentParser(description='Clone a reference HWPX style and apply it to Markdown content')
    ap.add_argument('reference', help='reference .hwpx whose style to clone')
    ap.add_argument('content', help='markdown/txt content file (use - for stdin)')
    ap.add_argument('-o', '--out', required=True, help='output .hwpx path')
    ap.add_argument('--meta', action='append', default=[],
                    help='repeatable key=value for content.hpf metadata (e.g. creator=...)')
    args = ap.parse_args()

    md_text = sys.stdin.read() if args.content == '-' else Path(args.content).read_text(encoding='utf-8')
    meta = {}
    for kv in args.meta:
        if '=' not in kv:
            raise SystemExit(f'--meta expects key=value, got: {kv!r}')
        k, _, v = kv.partition('=')
        meta[k.strip()] = v

    report = clone(args.reference, md_text, args.out, meta or None)
    print(f'wrote: {args.out}')
    print(f'  body style id: {report["body_style_id"]}')
    print(f'  heading styles: {report["heading_style_ids"]}')
    print(f'  bullet paraPr: {report["bullet_parapr"]}')
    print(f'  paragraphs: {report["paragraph_count"]}')
    if report['warnings']:
        for w in report['warnings']:
            print(f'  warning: {w}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
