#!/usr/bin/env node
/**
 * Extract Markdown-ish text from a legacy HWP 5.0 binary file using @rhwp/core.
 *
 * Unlike HWPX (which is XML and has explicit heading/table/list structure),
 * HWP exposes only a layout-level view via `getPageTextLayout`: each text run
 * comes with x/y coordinates, font info, and a paraShapeId. We reconstruct a
 * best-effort Markdown by grouping runs by Y (into lines), collapsing lines
 * that share a paraShapeId into paragraphs, and converting bullet glyphs to
 * Markdown list markers.
 *
 * Limitations (v0.1):
 * - Tables are flattened to rows with " | " separators (no GFM header row).
 * - Headings aren't detected; Hangul auto-numbers like "1." remain as text.
 * - No image extraction.
 */

import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { initSync, HwpDocument } from '@rhwp/core';

const Y_LINE_EPS = 3;   // pts — same Y bucket
const X_CELL_GAP = 40;  // pts — horizontal gap that implies a table column

function parseArgs(argv) {
  const opts = { input: null, out: null };
  const rest = argv.slice(2);
  while (rest.length) {
    const a = rest.shift();
    if (a === '-o' || a === '--out') opts.out = rest.shift();
    else if (a === '-h' || a === '--help') {
      console.log('Usage: _hwp_extract.mjs <input.hwp> [-o out.md]');
      process.exit(0);
    } else if (!opts.input) opts.input = a;
    else throw new Error(`unexpected arg: ${a}`);
  }
  if (!opts.input) {
    console.error('error: input .hwp path required');
    process.exit(2);
  }
  return opts;
}

function linesFromRuns(runs) {
  const sorted = runs
    .filter((r) => r.text !== undefined)
    .slice()
    .sort((a, b) => (a.y - b.y) || (a.x - b.x));

  const lines = [];
  let cur = null;
  for (const r of sorted) {
    if (!cur || Math.abs(r.y - cur.y) > Y_LINE_EPS) {
      cur = { y: r.y, pid: r.paraShapeId, runs: [] };
      lines.push(cur);
    }
    cur.runs.push(r);
  }
  return lines;
}

function lineToText(line) {
  const parts = [];
  let prevEndX = null;
  for (const r of line.runs) {
    const t = r.text;
    if (!t) continue;
    if (prevEndX !== null && r.x - prevEndX > X_CELL_GAP) parts.push(' | ');
    parts.push(t);
    prevEndX = r.x + r.w;
  }
  return parts.join('').replace(/\s+$/, '');
}

function mdFromLines(lines) {
  // Paragraph boundaries: empty-text line, or paraShapeId change.
  // Everything else within a paragraph joins with a single newline.
  const out = [];
  let prevPid = null;
  for (const line of lines) {
    const text = lineToText(line);
    if (text === '') {
      if (out.length && out[out.length - 1] !== '') out.push('');
      prevPid = line.pid;
      continue;
    }
    if (prevPid !== null && line.pid !== prevPid) {
      if (out.length && out[out.length - 1] !== '') out.push('');
    }

    let body = text;
    const bulletMatch = body.match(/^([•○◦▪▫■□●·])\s*(.*)$/);
    if (bulletMatch) body = `- ${bulletMatch[2]}`;

    out.push(body);
    prevPid = line.pid;
  }

  const collapsed = [];
  let blank = false;
  for (const l of out) {
    if (l === '') {
      if (!blank && collapsed.length) collapsed.push('');
      blank = true;
    } else {
      collapsed.push(l);
      blank = false;
    }
  }
  return collapsed.join('\n').trim() + '\n';
}

function convert(inputPath) {
  const require = createRequire(import.meta.url);
  initSync({ module: readFileSync(require.resolve('@rhwp/core/rhwp_bg.wasm')) });
  const doc = new HwpDocument(new Uint8Array(readFileSync(inputPath)));
  const pages = doc.pageCount();

  const pageMds = [];
  for (let i = 0; i < pages; i++) {
    const layout = JSON.parse(doc.getPageTextLayout(i));
    const lines = linesFromRuns(layout.runs ?? []);
    pageMds.push(mdFromLines(lines));
  }
  doc.free();
  return pageMds.join('\n').trim() + '\n';
}

function main() {
  const opts = parseArgs(process.argv);
  const md = convert(opts.input);
  if (opts.out) {
    writeFileSync(opts.out, md, 'utf-8');
    console.error(`wrote: ${opts.out}`);
  } else {
    process.stdout.write(md);
  }
}

main();
