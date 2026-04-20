#!/usr/bin/env node
/**
 * Render HWPX pages to SVG (or PNG) using @rhwp/core.
 *
 * Usage:
 *   node render_preview.mjs <input.hwpx> [--out <dir>] [--format svg|png]
 *                           [--pages 1,2,5-7] [--scale 2]
 *
 * Outputs go to `<input>.preview/` by default, one file per page.
 */

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, basename, join, resolve } from 'node:path';
import { createRequire } from 'node:module';
import { initSync, HwpDocument } from '@rhwp/core';

const require = createRequire(import.meta.url);

function parseArgs(argv) {
  const opts = { input: null, out: null, format: 'svg', pages: null, scale: 2 };
  const rest = argv.slice(2);
  while (rest.length) {
    const a = rest.shift();
    if (a === '--out')        opts.out = rest.shift();
    else if (a === '--format') opts.format = rest.shift();
    else if (a === '--pages')  opts.pages = rest.shift();
    else if (a === '--scale')  opts.scale = Number(rest.shift());
    else if (a === '-h' || a === '--help') {
      console.log('Usage: render_preview.mjs <input.hwpx> [--out dir] [--format svg|png] [--pages list] [--scale 2]');
      process.exit(0);
    }
    else if (!opts.input) opts.input = a;
    else throw new Error(`unexpected arg: ${a}`);
  }
  if (!opts.input) {
    console.error('error: input .hwpx path required');
    process.exit(2);
  }
  if (!['svg', 'png'].includes(opts.format)) {
    console.error(`error: --format must be svg or png, got: ${opts.format}`);
    process.exit(2);
  }
  return opts;
}

function expandPages(spec, total) {
  if (!spec) return Array.from({ length: total }, (_, i) => i);
  const out = new Set();
  for (const part of spec.split(',')) {
    const s = part.trim();
    if (!s) continue;
    if (s.includes('-')) {
      const [a, b] = s.split('-').map(Number);
      for (let i = a; i <= b; i++) out.add(i - 1);
    } else {
      out.add(Number(s) - 1);
    }
  }
  return [...out].filter((i) => i >= 0 && i < total).sort((a, b) => a - b);
}

async function main() {
  const opts = parseArgs(process.argv);

  const wasmPath = require.resolve('@rhwp/core/rhwp_bg.wasm');
  initSync({ module: readFileSync(wasmPath) });

  const data = readFileSync(opts.input);
  const doc = new HwpDocument(new Uint8Array(data));
  const total = doc.pageCount();
  const pages = expandPages(opts.pages, total);
  if (pages.length === 0) {
    console.error(`error: no pages selected (document has ${total} page(s))`);
    process.exit(1);
  }

  const outDir = opts.out ?? resolve(dirname(opts.input), `${basename(opts.input)}.preview`);
  mkdirSync(outDir, { recursive: true });

  let sharp = null;
  if (opts.format === 'png') {
    try {
      ({ default: sharp } = await import('sharp'));
    } catch {
      console.error('error: --format=png requires the "sharp" package. run: npm i sharp');
      process.exit(3);
    }
  }

  const written = [];
  for (const i of pages) {
    const svg = doc.renderPageSvg(i);
    const padN = String(i + 1).padStart(2, '0');
    if (opts.format === 'svg') {
      const p = join(outDir, `page-${padN}.svg`);
      writeFileSync(p, svg, 'utf-8');
      written.push(p);
    } else {
      const buf = await sharp(Buffer.from(svg), { density: 96 * opts.scale }).png().toBuffer();
      const p = join(outDir, `page-${padN}.png`);
      writeFileSync(p, buf);
      written.push(p);
    }
  }

  doc.free();
  console.log(`rendered ${written.length} page(s) -> ${outDir}`);
  for (const p of written) console.log(`  ${p}`);
}

main().catch((err) => {
  console.error('render_preview failed:', err);
  process.exit(1);
});
