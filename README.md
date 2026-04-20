# rhwp-skill

한글(HWP/HWPX) 문서를 **Claude Code**와 **Cursor**에서 함께 읽고·요약하고·생성하고·템플릿을 채우는 스킬입니다.
읽기/렌더는 [rhwp](https://github.com/edwardkim/rhwp)(MIT, Rust+WASM) 코어를, 쓰기·템플릿은 자체 구현(Python `lxml`+`zipfile`)을 사용합니다.

## 기능

| 기능 | 엔진 | CLI |
|---|---|---|
| HWP/HWPX → Markdown | `@rhwp/core` | `node skill/scripts/to_markdown.mjs` |
| 문서 요약 준비(캐시) | Node | `node skill/scripts/summarize_prepare.mjs` |
| Markdown/TXT → HWPX | Python | `python skill/scripts/md_to_hwpx.py` |
| 템플릿 HWPX 채우기 | Python | `python skill/scripts/fill_template.py` |
| 페이지 미리보기(SVG/PNG) | `@rhwp/core` | `node skill/scripts/render_preview.mjs` |

## 설치

**POSIX (macOS/Linux):**

```bash
curl -fsSL https://raw.githubusercontent.com/iamupd/rhwp-skill/main/install.sh | bash
```

**Windows PowerShell:**

```powershell
iwr -useb https://raw.githubusercontent.com/iamupd/rhwp-skill/main/install.ps1 | iex
```

설치 스크립트가 수행:

1. 저장소를 `~/.rhwp-skill`(Win: `%USERPROFILE%\.rhwp-skill`)에 clone
2. `npm ci` + `pip install -e .`
3. `skill/` → `~/.claude/skills/rhwp/`로 복사
4. Cursor 감지 시 `adapters/cursor/rhwp.mdc`를 `~/.cursor/rules/`에 복사
5. 스모크 테스트

## 사전 요구 사항

- **Node.js 20+**, **Python 3.10+**
- (선택) 한컴 기본 글꼴 — 생성된 HWPX를 한글 뷰어에서 동일하게 보려면 설치 권장

## 업데이트

```bash
cd ~/.rhwp-skill
git pull
npm update @rhwp/core
pip install -e . --upgrade
bash install.sh --reinstall-only
```

## 개발

```bash
git clone https://github.com/iamupd/rhwp-skill
cd rhwp-skill
npm ci
pip install -e .
npm test   # evals 실행
```

## 라이선스

MIT. rhwp 역시 MIT이므로 배포·상업 이용 모두 자유롭습니다. 외부 프로젝트 코드는 복사하지 않고 자체 구현 + 공개 표준(KS X 6101/OWPML)만 참고했습니다.
