#!/usr/bin/env python3
"""Prepare an HWPX file for LLM summarization.

Ensures a converted Markdown view exists in the user cache and prints its
absolute path. Re-runs the conversion only when the source file has changed
(keyed on absolute path + mtime_ns + size).

Cache location:
  - Windows: %LOCALAPPDATA%\\hwp-skill\\cache\\md
  - POSIX:   $XDG_CACHE_HOME/hwp-skill/md (falls back to ~/.cache)
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from to_markdown import convert  # noqa: E402


def _cache_root() -> Path:
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA') or str(Path.home() / 'AppData' / 'Local')
        return Path(base) / 'hwp-skill' / 'cache' / 'md'
    xdg = os.environ.get('XDG_CACHE_HOME')
    base = Path(xdg) if xdg else Path.home() / '.cache'
    return base / 'hwp-skill' / 'md'


def _cache_key(src: Path) -> str:
    st = src.stat()
    payload = f'{src.resolve()}|{st.st_mtime_ns}|{st.st_size}'
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def prepare(src: Path, *, force: bool = False) -> Path:
    key = _cache_key(src)
    root = _cache_root()
    root.mkdir(parents=True, exist_ok=True)
    cache_path = root / f'{key}.md'
    if cache_path.exists() and not force:
        return cache_path
    md = convert(src)
    cache_path.write_text(md, encoding='utf-8')
    return cache_path


def main() -> int:
    ap = argparse.ArgumentParser(description='Convert and cache HWPX as Markdown')
    ap.add_argument('input', help='.hwpx file path')
    ap.add_argument('--force', action='store_true', help='ignore existing cache')
    ap.add_argument('--print-content', action='store_true',
                    help='also print the Markdown content after the path')
    args = ap.parse_args()

    src = Path(args.input)
    if not src.exists():
        print(f'error: not found: {src}', file=sys.stderr)
        return 2
    if src.suffix.lower() == '.hwp':
        print('error: legacy .hwp binary is not supported. '
              'Save as .hwpx in Hangul first.', file=sys.stderr)
        return 3
    if src.suffix.lower() != '.hwpx':
        print(f'error: not a .hwpx file: {src}', file=sys.stderr)
        return 2

    path = prepare(src, force=args.force)
    print(path)
    if args.print_content:
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass
        sys.stdout.write('\n')
        sys.stdout.write(path.read_text(encoding='utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
