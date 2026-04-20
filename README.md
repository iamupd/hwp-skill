# hwp-skill

> Claude Code와 Cursor에서 **한글(HWP/HWPX) 문서**를 읽고·요약하고·생성하고·템플릿 채우고·미리보기까지 한 번에.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/iamupd/hwp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/iamupd/hwp-skill/actions)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-FF9E2F)](https://claude.com/claude-code)
[![Cursor Rule](https://img.shields.io/badge/Cursor-Rule-3B82F6)](https://cursor.com)

---

## 왜 이 프로젝트인가

| | hwp-skill | python-hwpx | hwp.js | pyhwp |
|---|---|---|---|---|
| 라이선스 | **MIT** (상업 이용 OK) | Non-Commercial | Apache-2.0 | AGPL-3.0 |
| HWPX 읽기 | ✅ | ✅ | ❌ | ❌ |
| HWPX 쓰기 | ✅ (템플릿·치환·생성) | ✅ | ❌ | ❌ |
| HWP 5.0 읽기 | ✅ | ❌ | ✅ (뷰어) | ✅ |
| 페이지 렌더 | ✅ SVG/PNG | ❌ | △ 뷰어 | ❌ |
| Claude Code / Cursor 통합 | ✅ 원라인 설치 | ❌ | ❌ | ❌ |
| 최신 활동 | 2026-04 활성 | 2026-04 | 2020-10 정지 | 불명 |

**핵심 차이**: 상업 이용이 자유로운 **MIT** + **Claude Code·Cursor 생태계 원라인 통합** + **HWP/HWPX 양쪽 읽기/쓰기/렌더를 한 스킬에서 모두 처리**.

## 기능

| 기능 | 엔진 | CLI |
|---|---|---|
| HWP/HWPX → Markdown | lxml (HWPX) / `@rhwp/core` (HWP) | `python skill/scripts/to_markdown.py <file>` |
| 요약 전 변환·캐시 | Python | `python skill/scripts/summarize_prepare.py <file>` |
| Markdown → HWPX | Python (자체 구현) | `python skill/scripts/md_to_hwpx.py <file.md> -o out.hwpx` |
| 템플릿 `{{var}}` 채우기 | Python | `python skill/scripts/fill_template.py <tmpl.hwpx> -o out.hwpx --vars-json v.json` |
| 페이지 미리보기 SVG/PNG | `@rhwp/core` (MIT) | `node skill/scripts/render_preview.mjs <file>` |

## 원라인 설치

**POSIX (macOS/Linux):**

```bash
curl -fsSL https://raw.githubusercontent.com/iamupd/hwp-skill/main/install.sh | bash
```

**Windows PowerShell:**

```powershell
iwr -useb https://raw.githubusercontent.com/iamupd/hwp-skill/main/install.ps1 | iex
```

설치 스크립트가 수행하는 것:

1. 저장소를 `~/.hwp-skill`(Win: `%USERPROFILE%\.hwp-skill`)에 clone
2. Node 의존성(`@rhwp/core`, `sharp`) + Python 의존성(`lxml`, `markdown-it-py`) 설치
3. `skill/` → `~/.claude/skills/hwp/`로 복사 (Claude Code용)
4. Cursor 감지 시 `adapters/cursor/hwp.mdc` → `~/.cursor/rules/hwp.mdc` (Cursor용)
5. 스모크 테스트 1회

### 사전 요구 사항

- **Node.js 20+**, **Python 3.10+**, **Git**
- (선택) 한컴 기본 글꼴 — 생성 HWPX를 한글 뷰어에서 동일하게 보려면

## 사용 예 (Claude Code / Cursor)

**"이 한글 파일 요약해줘"** — 사용자가 `.hwp`나 `.hwpx`를 드래그하면 스킬이:

1. `summarize_prepare.py`로 Markdown 변환 + 캐시
2. LLM이 Markdown을 읽고 요약

**"이 양식에 내용 채워서 한글 문서 만들어줘"** — 사용자가 템플릿 `.hwpx`와 데이터를 주면:

1. `fill_template.py`가 `{{var}}` 치환 (lineseg 캐시 자동 무효화로 자간 깨짐 방지)
2. `render_preview.mjs`로 결과 페이지를 이미지로 확인시켜 검증

## 업데이트

```bash
cd ~/.hwp-skill
git pull
npm update @rhwp/core
python -m pip install --upgrade -e .
bash install.sh --reinstall-only   # Windows: powershell -File install.ps1 --reinstall-only
```

## 개발

```bash
git clone https://github.com/iamupd/hwp-skill
cd hwp-skill
npm ci
python -m pip install -e .
python skill/evals/run.py   # 7종 회귀 테스트
```

## 로드맵

- **v0.1** (현재): HWPX 읽기·쓰기·템플릿·미리보기 + HWP 읽기
- **v0.2**: 표·헤딩을 GFM 수준까지 복원, MD 리스트/표를 HWPX 네이티브 블록으로 생성
- **v0.3**: 수식(MathJax) 매핑, 이미지 임베드 자동화, HWP 쓰기 우회(Windows COM)
- **v1.0**: 모든 변환 경로 `@rhwp/core` 쓰기 API로 일원화(업스트림 성숙 시)

## 기여

Good first issues 환영합니다:
- 추가 템플릿(`report.hwpx` 외 공문·기안문·품의서)
- 새 플레이스홀더 문법(`{{#each}}`, `{{#if}}`)
- 한글 수식·각주 MD 매핑
- 영어 README 번역

## 관련 프로젝트

- [rhwp](https://github.com/edwardkim/rhwp) — 본 스킬이 페이지 렌더·HWP 읽기에 사용하는 Rust+WASM 코어 (MIT)
- OWPML / KS X 6101 — HWPX 공개 표준

## 라이선스

MIT. 외부 프로젝트 코드를 복사하지 않고 자체 구현 + 공개 표준만 참고했습니다. 상업 이용·수정·재배포 모두 자유.
