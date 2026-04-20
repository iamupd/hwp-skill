---
name: hwp
description: "HWP/HWPX 한글 문서를 읽고, 요약 준비하고, 생성하고, 템플릿을 채우고, 참고 문서 스타일을 클론하는 스킬. '한글 문서', '한글 파일', '.hwp', '.hwpx', '한글 보고서', '공문', '기안문', '한글로 작성', '한글로 변환' 요청에 반드시 사용한다. HWPX는 OWPML(KS X 6101)을 lxml로 직접 파싱하며, 레거시 .hwp 바이너리는 의존성 없는 OLE 스캔으로 본문 텍스트를 추출한다. 쓰기·템플릿·스타일 클론은 HWPX만 지원. Python만으로 동작, MIT."
---

# hwp-skill

한글 HWPX 문서용 Python 전용 스킬. 설치 경로는 `~/.hwp-skill/skill/`이며 모든 스크립트 경로는 이 디렉터리 기준이다.

## 1. 언제 이 스킬을 쓰는가

| 사용자 요청 | 매핑 |
|---|---|
| "이 hwpx 요약·분석해줘" | `summarize_prepare.py` → Markdown 캐시 → LLM 요약 |
| "한글 파일을 마크다운으로 바꿔줘" | `to_markdown.py` |
| "이 내용을 한글 문서로 만들어줘" | `md_to_hwpx.py` (기본 템플릿) |
| "이 템플릿에 내용 채워줘" | `fill_template.py` |
| "이 문서의 **스타일에 맞춰** 내 글을 한글 문서로 만들어줘" | `clone_style.py` |
| "이 스타일을 **템플릿으로 추출해 저장**해둬 (나중에 여러 번 쓸 거야)" | `analyze_style.py` → 결과를 이후 `clone_style.py`에 재입력 |
| "`.hwp` 파일 ..." | "한글에서 `.hwpx` 로 저장 후 다시 주세요" 안내 |
| "미리보기 / 어떻게 생겼는지" | 사용자에게 원본 `.hwpx`를 한글·한컴뷰어·LibreOffice로 직접 열어보라고 안내 |

## 2. 지원 범위 (v0.1)

| 포맷 | 읽기 | 쓰기 |
|---|---|---|
| **HWPX** (`.hwpx`) | ✅ 네이티브 OWPML — 제목·본문·표·불릿·굵게/기울임 | ✅ 템플릿 `{{var}}` 치환 · Markdown → HWPX · **참고 문서 스타일 클론** |
| **HWP 5.0 바이너리** (`.hwp`) | ✅ 의존성 없는 OLE 스캔 (본문 텍스트·일부 제목 매핑) | ❌ |

- **스타일 클론**: 참고 HWPX의 폰트·스타일·페이지 설정·글머리표 paraPr을 그대로 유지한 채 사용자의 Markdown을 입혀 새 HWPX를 만든다. 참고 문서에 `{{var}}` 같은 플레이스홀더가 없어도 동작.
- **HWP 바이너리 읽기**: 표준 라이브러리만으로 UTF-16LE 스캔 → Markdown. HWPX 대비 구조(표·리스트) 정확도는 낮으므로, 원본을 한글에서 `.hwpx` 로 재저장할 수 있으면 그쪽을 권장.
- 외부 렌더 엔진·뷰어 프로세스 의존 없음. 순수 Python(`lxml` + `zipfile` + `markdown-it-py`) 으로 동작.
- **라이선스**: MIT, 상업 이용 자유.

## 3. 스크립트 CLI 레퍼런스

```bash
# 1) HWPX → Markdown (stdout 또는 -o 파일)
python ~/.hwp-skill/skill/scripts/to_markdown.py <file.hwpx> [-o out.md]

# 2) 요약 전 변환·캐시 (Markdown 캐시 경로를 stdout에 출력)
python ~/.hwp-skill/skill/scripts/summarize_prepare.py <file.hwpx> [--force] [--print-content]

# 3) Markdown/TXT → HWPX (기본 템플릿 사용, --template로 다른 템플릿 지정 가능)
python ~/.hwp-skill/skill/scripts/md_to_hwpx.py <file.md> -o <out.hwpx> \
  [--template <tmpl.hwpx>] [--title "..."] [--var author="..."]

# 4) 템플릿 채우기 ({{var}} 치환)
python ~/.hwp-skill/skill/scripts/fill_template.py <tmpl.hwpx> -o <out.hwpx> \
  --vars-json vars.json
# 또는 반복 --var:
python ~/.hwp-skill/skill/scripts/fill_template.py <tmpl.hwpx> -o <out.hwpx> \
  --var title="..." --var date="..." --var body="..."

# 5) 참고 문서 스타일을 내 MD에 입혀 새 HWPX 생성 (스타일 클론)
python ~/.hwp-skill/skill/scripts/clone_style.py <reference.hwpx> <content.md> \
  -o <out.hwpx> [--meta creator="..."]

# 6) 스타일을 재사용 가능한 템플릿으로 미리 분리 (analyze → N회 apply)
python ~/.hwp-skill/skill/scripts/analyze_style.py <reference.hwpx> -o <style.hwpx>
# 이후 같은 스타일을 여러 번 쓸 때:
python ~/.hwp-skill/skill/scripts/clone_style.py <style.hwpx> <content1.md> -o out1.hwpx
python ~/.hwp-skill/skill/scripts/clone_style.py <style.hwpx> <content2.md> -o out2.hwpx
```

## 4. 필수 준수 규칙

1. **요약·분석 요청엔 반드시 `summarize_prepare.py` 먼저.** 같은 파일을 두 번 파싱하지 않는다. 캐시 키는 `abs_path + mtime_ns + size`.
2. **사용자 업로드 템플릿 우선.** `.hwpx`가 업로드되어 있고 "이 양식으로" 같은 문구가 있으면 100% 그 파일 사용. 없으면 `~/.hwp-skill/skill/assets/templates/report.hwpx`.
3. **시각 검증은 사용자에게 위임.** 생성·치환한 `.hwpx`는 사용자에게 경로를 제시하고 "한글 프로그램에서 열어 확인해 주세요"라고 안내한다.
4. **절대경로 사용.** Windows/Unix 혼용 — `pathlib.Path.resolve()` 수준에서 처리.
5. **linesegarray 캐시 주의.** 템플릿의 텍스트 길이를 크게 바꾸는 치환 후에는 해당 문단의 `<hp:linesegarray>` 내 `<hp:lineseg>`를 제거해야 한다. `fill_template.py`는 자동 처리. 직접 XML을 만질 때는 `references/namespace-pitfalls.md` 참조.
6. **mimetype 규칙.** HWPX ZIP의 `mimetype` 엔트리는 첫 번째이자 `STORED`(비압축). `_hwpx_io.write_hwpx()` 사용 시 자동 보장.

## 5. 참조 문서

- `references/hwpx-owpml.md` — OWPML 문단·표·헤딩 매핑 규칙
- `references/namespace-pitfalls.md` — 한글 뷰어가 까다롭게 구는 함정들
- `references/placeholder-syntax.md` — `{{var}}` 및 미래 확장 예정 문법

## 6. 업데이트

```bash
cd ~/.hwp-skill
git pull
python -m pip install --upgrade -e .
bash install.sh --reinstall-only   # Windows: powershell -File install.ps1 --reinstall-only
```
