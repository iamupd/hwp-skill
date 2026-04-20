---
name: hwp
description: "HWP/HWPX 한글 문서를 읽고, 요약 준비하고, 생성하고, 템플릿을 채우고, 페이지를 미리보기 하는 스킬. '한글 문서', '한글 파일', 'hwpx', 'HWPX', '.hwp', '.hwpx 파일 만들어줘', '한글 보고서', '공문', '기안문', '한글로 작성', '한글로 변환'과 같은 요청이 나오면 반드시 이 스킬을 사용한다. OWPML(KS X 6101) XML을 lxml로 직접 다루고, 페이지 미리보기는 @rhwp/core(WASM)를 사용한다. 일반 Word(.docx)는 docx 스킬, 텍스트 한글화는 일반 번역으로 분리한다."
---

# hwp-skill

한글 HWPX 문서용 통합 스킬. 설치 경로는 사용자 홈의 `~/.hwp-skill/skill/`이며, 모든 스크립트 경로는 이 디렉터리 기준이다.

## 1. 언제 이 스킬을 쓰는가

| 사용자 요청 | 매핑 |
|---|---|
| "이 .hwp / .hwpx 요약·분석해줘" | `summarize_prepare.py` → Markdown → LLM 요약 |
| "한글 파일을 마크다운으로 바꿔줘" | `to_markdown.py` (hwpx/hwp 모두) |
| "이 내용을 한글 문서로 만들어줘" | `md_to_hwpx.py` (기본 템플릿) |
| "이 템플릿에 내용 채워줘" | `fill_template.py` |
| "한글 페이지 어떻게 생겼는지 보여줘" | `render_preview.mjs` |
| ".hwp로 저장해줘" | HWPX로 생성 후 "한글 프로그램에서 .hwp로 저장하세요" 안내 |

## 2. 지원 범위 (v0.1)

| 포맷 | 읽기 | 쓰기 | 미리보기 |
|---|---|---|---|
| **HWPX** | ✅ 네이티브 OWPML (제목·본문·표·불릿·굵게/기울임) | ✅ 템플릿 `{{var}}` 치환 · MD→HWPX | ✅ SVG/PNG |
| **HWP 5.0 (레거시 바이너리)** | ✅ `@rhwp/core` 레이아웃 추출 (텍스트·표 플래튼) | ❌ — HWPX로 생성 후 한글에서 `.hwp`로 저장 안내 | ✅ SVG/PNG |

- **상업 이용**: 스킬 본체 MIT. `@rhwp/core`도 MIT.
- HWP 읽기는 좌표 기반 복원이라 구조(heading/표 구분선) 정확도가 HWPX 대비 낮다. 원본 포맷을 선택할 수 있으면 HWPX 권장.

## 3. 스크립트 CLI 레퍼런스

```bash
# 1) HWPX → Markdown (stdout 또는 -o 파일)
python ~/.hwp-skill/skill/scripts/to_markdown.py <file.hwpx> [-o out.md]

# 2) 요약 준비 (캐시 자동 관리, Markdown 캐시 경로를 stdout에 출력)
python ~/.hwp-skill/skill/scripts/summarize_prepare.py <file.hwpx> [--force] [--print-content]

# 3) Markdown/TXT → HWPX (기본 템플릿 사용, --template로 다른 템플릿 지정 가능)
python ~/.hwp-skill/skill/scripts/md_to_hwpx.py <file.md> -o <out.hwpx> \
  [--template <tmpl.hwpx>] [--title "..."] [--var author="..."]

# 4) 템플릿 채우기 ({{var}} 치환)
python ~/.hwp-skill/skill/scripts/fill_template.py <tmpl.hwpx> -o <out.hwpx> \
  --vars-json vars.json
# 또는
python ~/.hwp-skill/skill/scripts/fill_template.py <tmpl.hwpx> -o <out.hwpx> \
  --var title="..." --var date="..." --var body="..."

# 5) 페이지 미리보기 (SVG 또는 PNG)
node ~/.hwp-skill/skill/scripts/render_preview.mjs <file.hwpx> \
  [--out <dir>] [--format svg|png] [--pages 1,2,5-7] [--scale 2]
```

## 4. 필수 준수 규칙

1. **요약/분석 요청에는 반드시 `summarize_prepare.py` 먼저**. 같은 파일을 두 번 파싱하지 않는다. 캐시 키는 `abs_path + mtime_ns + size`.
2. **사용자 업로드 템플릿 우선**. `.hwpx`가 업로드되어 있고 "이 양식으로" 같은 문구가 있으면 100% 그 파일 사용. 없으면 `~/.hwp-skill/skill/assets/templates/report.hwpx`.
3. **치환·생성 후 시각 검증**: 중요한 산출물은 `render_preview.mjs`로 1쪽 이상 렌더해 사용자에게 이미지로 확인시킨다.
4. **절대경로 사용**. Windows/Unix 혼용 — 경로는 `Path.resolve` 수준에서 처리.
5. **linesegarray 캐시 주의**: 템플릿의 텍스트 길이를 크게 바꾸는 치환 후에는 해당 문단의 `<hp:linesegarray>` 내 `<hp:lineseg>`를 제거해야 한다. `fill_template.py`는 자동 처리. 직접 XML을 만질 때는 `references/namespace-pitfalls.md` 참조.
6. **mimetype 규칙**: HWPX ZIP의 `mimetype` 엔트리는 첫 번째이자 `STORED`(비압축). `_hwpx_io.write_hwpx()` 사용 시 자동 보장.

## 5. 참조 문서

- `references/hwpx-owpml.md` — OWPML 문단·표·헤딩 매핑 규칙
- `references/namespace-pitfalls.md` — 한글 뷰어가 까다롭게 구는 함정들
- `references/placeholder-syntax.md` — `{{var}}` 및 미래 확장 예정 문법
- `references/rhwp-core-api.md` — `@rhwp/core` 사용 레시피 (미리보기 전용)

## 6. 업데이트

```bash
cd ~/.hwp-skill && git pull
npm update @rhwp/core
python -m pip install --upgrade -e .
bash install.sh --reinstall-only   # Windows: powershell -File install.ps1 --reinstall-only
```
