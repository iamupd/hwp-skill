#!/usr/bin/env python3
"""Evals runner — read evals.json and verify each declared assertion.

Run from repo root:
  python skill/evals/run.py
Exit code is the number of failures (0 on success).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EVALS_JSON = Path(__file__).parent / 'evals.json'
OUT_DIR = Path(__file__).parent / '_out'


def _run(cmd: list[str]) -> tuple[int, str, str]:
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
    res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True,
                         encoding='utf-8', errors='replace', env=env)
    return res.returncode, res.stdout, res.stderr


def _assert(name: str, ok: bool, detail: str = '') -> bool:
    status = 'PASS' if ok else 'FAIL'
    print(f'  [{status}] {name}' + (f' — {detail}' if detail else ''))
    return ok


def _check_standard(ev: dict) -> bool:
    cmd = ev['cmd']
    exp = ev.get('expect', {})
    code, out, err = _run(cmd)
    ok = True
    ok &= _assert(f'exit_code == {exp.get("exit_code", 0)}',
                  code == exp.get('exit_code', 0),
                  f'got {code}. stderr: {err.strip()[:200]}')
    if 'stdout_contains' in exp:
        ok &= _assert(f'stdout contains {exp["stdout_contains"]!r}',
                      exp['stdout_contains'] in out)
    if 'stdout_equals_file' in exp:
        gold = (REPO_ROOT / exp['stdout_equals_file']).read_text(encoding='utf-8')
        ok &= _assert(f'stdout == {exp["stdout_equals_file"]}',
                      out == gold,
                      f'len(out)={len(out)} len(gold)={len(gold)}')
    if exp.get('stdout_is_existing_file'):
        p = Path(out.strip().splitlines()[0])
        ok &= _assert('stdout path exists', p.is_file(), str(p))
    if 'creates_file' in exp:
        p = REPO_ROOT / exp['creates_file']
        ok &= _assert(f'creates {exp["creates_file"]}', p.is_file())
    return ok


def _check_cache_timing() -> bool:
    cmd = ['python', 'skill/scripts/summarize_prepare.py',
           'skill/evals/fixtures/sample.hwpx']
    _run(['python', 'skill/scripts/summarize_prepare.py',
          '--force', 'skill/evals/fixtures/sample.hwpx'])  # prime
    t0 = time.perf_counter()
    c1, _, _ = _run(cmd + ['--force'])
    t_miss = time.perf_counter() - t0
    t0 = time.perf_counter()
    c2, _, _ = _run(cmd)
    t_hit = time.perf_counter() - t0
    ok = _assert('exit codes 0', c1 == 0 and c2 == 0)
    ok &= _assert(f'hit ({t_hit*1000:.1f}ms) < miss ({t_miss*1000:.1f}ms)',
                  t_hit < t_miss)
    return ok


def _check_analyze_then_apply() -> bool:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    style = OUT_DIR / '_style.hwpx'
    c1, _, e1 = _run([
        'python', 'skill/scripts/analyze_style.py',
        'skill/evals/fixtures/sample.hwpx',
        '-o', str(style),
    ])
    ok = _assert('analyze_style exit 0', c1 == 0, e1.strip()[:200])
    ok &= _assert('style.hwpx created', style.is_file())
    md = OUT_DIR / '_content_for_style.md'
    md.write_text('# 재사용 제목\n\n본문 한 줄.\n\n- A\n- B\n', encoding='utf-8')
    out = OUT_DIR / '_applied.hwpx'
    c2, _, e2 = _run([
        'python', 'skill/scripts/clone_style.py',
        str(style), str(md), '-o', str(out),
    ])
    ok &= _assert('clone_style (apply) exit 0', c2 == 0, e2.strip()[:200])
    c3, text, e3 = _run(['python', 'skill/scripts/to_markdown.py', str(out)])
    ok &= _assert('to_markdown exit 0', c3 == 0, e3.strip()[:200])
    ok &= _assert('heading preserved', '# 재사용 제목' in text)
    ok &= _assert('bullet preserved', '- A' in text)
    return ok


def _check_clone_style_roundtrip() -> bool:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src_md = OUT_DIR / '_clone_in.md'
    src_md.write_text(
        '# 헤딩 테스트\n\n## 서브섹션\n\n본문 문장입니다.\n\n- 첫 항목\n- 두 번째 항목\n',
        encoding='utf-8',
    )
    hwpx = OUT_DIR / '_clone_out.hwpx'
    c1, _, e1 = _run([
        'python', 'skill/scripts/clone_style.py',
        'skill/evals/fixtures/sample.hwpx', str(src_md),
        '-o', str(hwpx),
    ])
    ok = _assert('clone_style exit 0', c1 == 0, e1.strip()[:200])
    c2, out, e2 = _run(['python', 'skill/scripts/to_markdown.py', str(hwpx)])
    ok &= _assert('to_markdown exit 0', c2 == 0, e2.strip()[:200])
    ok &= _assert('H1 preserved', '# 헤딩 테스트' in out)
    ok &= _assert('H2 preserved', '## 서브섹션' in out)
    ok &= _assert('bullet preserved', '- 첫 항목' in out)
    return ok


def _check_md_roundtrip() -> bool:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src_md = OUT_DIR / '_in.md'
    src_md.write_text('# 라운드트립 확인\n\n본문 문장입니다.\n', encoding='utf-8')
    hwpx = OUT_DIR / '_rt.hwpx'
    c1, _, e1 = _run(['python', 'skill/scripts/md_to_hwpx.py',
                      str(src_md), '-o', str(hwpx)])
    ok = _assert('md_to_hwpx exit 0', c1 == 0, e1.strip()[:200])
    c2, out, e2 = _run(['python', 'skill/scripts/to_markdown.py', str(hwpx)])
    ok &= _assert('to_markdown exit 0', c2 == 0, e2.strip()[:200])
    ok &= _assert('title preserved', '라운드트립 확인' in out)
    ok &= _assert('body preserved', '본문 문장입니다.' in out)
    return ok


def main() -> int:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR, ignore_errors=True)
    OUT_DIR.mkdir(parents=True)

    spec = json.loads(EVALS_JSON.read_text(encoding='utf-8'))
    failed = 0
    print(f'running {len(spec["evals"])} evals')
    for ev in spec['evals']:
        print(f'\n• {ev["id"]}: {ev["description"]}')
        if ev.get('skip_if_no_node') and not shutil.which('node'):
            print('  SKIP (node not found)')
            continue
        runner = ev.get('custom_runner')
        if runner == 'cache_timing':
            ok = _check_cache_timing()
        elif runner == 'md_roundtrip':
            ok = _check_md_roundtrip()
        elif runner == 'clone_style_roundtrip':
            ok = _check_clone_style_roundtrip()
        elif runner == 'analyze_then_apply':
            ok = _check_analyze_then_apply()
        else:
            ok = _check_standard(ev)
        if not ok:
            failed += 1
    print(f'\n{"=" * 40}\n{len(spec["evals"]) - failed}/{len(spec["evals"])} passed')
    return failed


if __name__ == '__main__':
    sys.exit(main())
