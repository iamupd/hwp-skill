# `@rhwp/core` 사용 레시피 (미리보기 전용)

rhwp-skill에서 `@rhwp/core`(MIT, Rust+WASM)는 **페이지 렌더**(SVG)에만 사용한다. 읽기/파싱은 Python+lxml로 대체했다 (HWPX는 네이티브 OWPML 파싱이 더 정확).

## 기본 초기화 (Node.js)

```js
import { initSync, HwpDocument } from '@rhwp/core';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const wasmPath = require.resolve('@rhwp/core/rhwp_bg.wasm');
initSync({ module: readFileSync(wasmPath) });
```

## 페이지 SVG

```js
const data = readFileSync('file.hwpx');
const doc = new HwpDocument(new Uint8Array(data));
const pages = doc.pageCount();
for (let i = 0; i < pages; i++) {
  const svg = doc.renderPageSvg(i);   // string
  // or: doc.renderPageHtml(i)
}
doc.free();
```

## 주요 API (읽기)

| 메서드 | 반환 | 비고 |
|---|---|---|
| `pageCount()` | `number` | 전체 페이지 수 |
| `renderPageSvg(i)` | `string` | 0-based 인덱스 |
| `renderPageHtml(i)` | `string` | HTML 버전 |
| `getSectionCount()` | `number` | 섹션 수 |
| `getParagraphCount(sec)` | `number` | 섹션 내 문단 수 |

## 주의

- rhwp의 **HWPX 쓰기는 v0.7.3 기준 비활성화**(#196). 스킬의 쓰기 경로에서는 사용하지 않음.
- HWP(레거시 바이너리) 읽기는 `HwpDocument` 생성자가 처리하지만, 텍스트 추출 API가 충분하지 않아 v0.1에서는 지원 보류.
- SVG 출력을 PNG로 변환하려면 `sharp`(이미 package.json 의존성)로 래스터라이즈.

## 버전 호환

현재 고정 버전: `^0.7.3`. rhwp는 활발히 개발 중이므로 메이저 변경 시 `render_preview.mjs`의 API 호출을 조정해야 한다. 릴리스 노트: https://github.com/edwardkim/rhwp/releases
