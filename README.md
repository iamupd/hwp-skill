# hwp-skill

> Claude Code와 Cursor에서 **한글(HWPX) 문서**를 읽고·요약하고·생성하고·템플릿까지 채우는 Python 전용 스킬.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/iamupd/hwp-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/iamupd/hwp-skill/actions)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-FF9E2F)](https://claude.com/claude-code)
[![Cursor Rule](https://img.shields.io/badge/Cursor-Rule-3B82F6)](https://cursor.com)

---

## 왜 이 프로젝트인가

| | **hwp-skill** | Canine89/hwpxskill | python-hwpx | pyhwp |
|---|---|---|---|---|
| 라이선스 | **MIT** (상업 이용 OK) | 미지정 (재배포 위험) | Non-Commercial | AGPL-3.0 |
| HWPX 읽기/쓰기 | ✅ | ✅ | ✅ | ❌ / ❌ |
| **참고 문서 스타일 클론** | ✅ `clone_style.py` | ❌ | ❌ | ❌ |
| `{{var}}` 템플릿 치환 + **자간 깨짐 자동 방어** | ✅ | △ | ❌ | ❌ |
| 요약 전 sha256 캐시 (15× hit) | ✅ | ❌ | ❌ | ❌ |
| 원라인 설치 (Claude + Cursor) | ✅ | ❌ (수동 복사) | ❌ | ❌ |
| 런타임 | Python만 (`lxml`) | Python | Python | Python 2.7~3.8 |
| 최신 활동 | 2026-04 활성 | 2026-03 | 2026-04 | 정지 |

**핵심 가치**: 상업 이용 자유로운 **MIT**, **Python 단일 런타임**, **Claude Code·Cursor 원라인 통합**, 그리고 다른 어디에도 없는 **"참고 문서 스타일을 내 글에 입히는" 클론 워크플로**.

## 기능

| 기능 | CLI |
|---|---|
| HWP/HWPX → Markdown | `python skill/scripts/to_markdown.py <file.hwp[x]>` |
| 요약 전 변환·캐시 | `python skill/scripts/summarize_prepare.py <file.hwpx>` |
| Markdown → HWPX | `python skill/scripts/md_to_hwpx.py <file.md> -o out.hwpx` |
| 템플릿 `{{var}}` 채우기 | `python skill/scripts/fill_template.py <tmpl.hwpx> -o out.hwpx --vars-json v.json` |
| **참고 문서 스타일 클론** | `python skill/scripts/clone_style.py <ref.hwpx> <content.md> -o out.hwpx` |
| **스타일 템플릿 추출(재사용)** | `python skill/scripts/analyze_style.py <ref.hwpx> -o style.hwpx` |

## 원라인 설치

**POSIX (macOS/Linux):**

```bash
curl -fsSL https://raw.githubusercontent.com/iamupd/hwp-skill/main/install.sh | bash
```

**Windows PowerShell:**

```powershell
iwr -useb https://raw.githubusercontent.com/iamupd/hwp-skill/main/install.ps1 | iex
```

설치 스크립트가 하는 일:

1. 저장소를 `~/.hwp-skill`(Win: `%USERPROFILE%\.hwp-skill`)에 clone
2. Python 의존성(`lxml`, `markdown-it-py`) 설치
3. `skill/` → `~/.claude/skills/hwp/`로 복사 (Claude Code용)
4. Cursor 감지 시 `adapters/cursor/hwp.mdc` → `~/.cursor/rules/hwp.mdc`
5. 스모크 테스트 1회

### 사전 요구 사항

- **Python 3.10+**, **Git**
- (선택) 한컴 기본 글꼴 — 생성한 HWPX를 한글 뷰어에서 동일하게 보려면

## 지원 범위

| 포맷 | 읽기 | 쓰기 |
|---|---|---|
| `.hwpx` (HWPX / OWPML) | ✅ 제목·본문·표·불릿·굵게/기울임 | ✅ 템플릿 치환 · MD→HWPX · 스타일 클론 |
| `.hwp` (레거시 바이너리) | ✅ 의존성 없는 OLE 스캔 (본문 텍스트 추출) | ❌ "한글에서 `.hwpx`로 저장 후 다시 주세요" 안내 |

> `.hwp` 파서는 [`iamupd/hwp-extractor`](https://github.com/iamupd/hwp-extractor)에서 이식한 무의존 구현입니다. 구조(표·제목 레벨) 정확도는 HWPX 경로가 더 높으므로, 원본을 한글에서 `.hwpx`로 재저장할 수 있으면 그쪽을 권장합니다.

## 사용 예 (Claude Code / Cursor)

**"이 한글 문서 요약해줘"** — 사용자가 `.hwpx`를 첨부하면:

1. `summarize_prepare.py`가 Markdown으로 변환하고 캐시
2. LLM이 그 Markdown을 읽고 요약

**"이 양식에 내용 채워서 문서 만들어줘"** — 사용자가 템플릿 `.hwpx`와 데이터를 주면:

1. `fill_template.py`가 `{{var}}` 치환
2. 치환된 문단의 `<hp:linesegarray>` 캐시를 자동 무효화 → 한글에서 열 때 자간 깨짐 없음
3. 결과 `.hwpx` 경로를 사용자에게 반환 — 한글·한컴뷰어·LibreOffice로 직접 열어 확인

**"이 기존 보고서의 스타일로 내 자료를 다시 뽑아줘"** — 사용자가 참고 `.hwpx` 1개와 내 `.md` 1개를 주면:

1. `clone_style.py`가 참고 문서의 폰트·스타일·페이지 설정·글머리표 paraPr을 그대로 유지
2. 내 Markdown의 `#` 제목은 "제목 1/개요 1" 스타일로, 불릿은 참고의 BULLET paraPr로, `**굵게**`는 bold charPr로 매핑
3. 결과 `.hwpx`는 참고 문서와 **동일한 시각 스타일**이지만 내용은 내 것

## 업데이트

```bash
cd ~/.hwp-skill
git pull
python -m pip install --upgrade -e .
bash install.sh --reinstall-only   # Windows: powershell -File install.ps1 --reinstall-only
```

## 개발

```bash
git clone https://github.com/iamupd/hwp-skill
cd hwp-skill
python -m pip install -e .
python skill/evals/run.py   # 6종 회귀 테스트
```

## 로드맵

- **v0.1** (현재): HWPX 읽기·쓰기·템플릿·요약 캐시 — Python 자립
- **v0.2**: MD 리스트/표를 HWPX 네이티브 블록으로 생성, 플레이스홀더 확장(`{{#each}}`)
- **v0.3**: 수식·각주 MD 매핑, 이미지 임베드 자동화
- **v0.4**: `.hwp` 레거시 지원 재평가 (한컴 COM 우회 혹은 업스트림 변화 감시)

## 기여

Good first issues 환영:
- 추가 템플릿 (공문·기안문·품의서)
- 새 플레이스홀더 문법 (`{{#each}}`, `{{#if}}`)
- 한국어 ↔ 영어 README
- 수식·각주 매핑

## 라이선스

MIT. 외부 프로젝트 코드를 복사하지 않고 자체 구현 + 공개 표준(KS X 6101 / OWPML)만 참고했습니다. 상업 이용·수정·재배포 모두 자유.
