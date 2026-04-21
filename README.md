<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![License][license-shield]][license-url]
[![CI][ci-shield]][ci-url]
[![Claude Code Skill][claude-shield]][claude-url]
[![Cursor Rule][cursor-shield]][cursor-url]

<!-- PROJECT TITLE -->
<br />
<div align="center">
  <h1 align="center">hwp-skill</h1>

  <p align="center">
    <strong>"이 보고서랑 똑같은 스타일로 만들어줘"</strong><br>Claude Code · Cursor가 참고 <code>.hwp/hwpx</code>의 폰트·여백·제목·글머리표 등의 스타일을 <strong>복제</strong>하여 내 Markdown에 입혀줍니다.
    <br />
    읽기 · 요약 · 생성 · 템플릿 채우기까지, 한글 문서용 Python 전용 스킬.
    <br />
    <br />
    <a href="#사용-예-claude-code--cursor">사용 예 보기</a>
    &middot;
    <a href="https://github.com/iamupd/hwp-skill/issues/new?labels=bug">버그 제보</a>
    &middot;
    <a href="https://github.com/iamupd/hwp-skill/issues/new?labels=enhancement">기능 요청</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>목차</summary>
  <ol>
    <li>
      <a href="#프로젝트-소개">프로젝트 소개</a>
      <ul>
        <li><a href="#빌드-스택">빌드 스택</a></li>
        <li><a href="#지원-범위">지원 범위</a></li>
      </ul>
    </li>
    <li>
      <a href="#시작하기">시작하기</a>
      <ul>
        <li><a href="#사전-요구-사항">사전 요구 사항</a></li>
        <li><a href="#설치">설치</a></li>
        <li><a href="#업데이트">업데이트</a></li>
        <li><a href="#개발자용-설치">개발자용 설치</a></li>
      </ul>
    </li>
    <li><a href="#기능">기능</a></li>
    <li><a href="#사용-예-claude-code--cursor">사용 예 (Claude Code / Cursor)</a></li>
    <li><a href="#로드맵">로드맵</a></li>
    <li><a href="#기여">기여</a></li>
    <li><a href="#라이선스">라이선스</a></li>
    <li><a href="#문의">문의</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## 프로젝트 소개

<div align="center">
  <a href="https://github.com/iamupd/hwp-skill">
    <img src="images/logo.png" alt="hwp-skill logo" width="480">
  </a>
</div>
<br><br>

한국에서 문서 작업을 해본 사람이라면 익숙한 장면이 있습니다.

> **"이 양식 그대로, 내용만 바꿔주세요."**

보고서·품의서·공문·제안서 — 양식은 이미 있습니다. 문제는 그 안의 스타일을 건드리지 않고 내용만 교체하는 일이 의외로 까다롭다는 점입니다. 한글에서 복사·붙여넣기 한 번이면 폰트가 꼬이고, 자간이 깨지고, 제목 스타일이 "바탕글"로 튀어버립니다. LLM을 끼워넣어도 마찬가지입니다. Claude·GPT는 `.hwpx`를 직접 읽지도 쓰지도 못합니다.

**그래서 `hwp-skill`을 만들었습니다.** 한글 문서와 LLM 사이에 서는 얇은 Python 레이어입니다. 한글 파일을 구조 보존 Markdown으로 읽어 LLM에 넘기고, 참고 양식의 폰트·여백·제목·글머리표를 **그대로 복제**해 다시 `.hwpx`로 뽑아냅니다.

왜 이 프로젝트인가:

- **문서 작업 시간의 대부분은 "내용"이 아니라 "양식 맞추기"에 쓰입니다.** 부장님 보고서의 들여쓰기, 법무팀의 번호 매기기, 공문의 고정 폰트. 반복 업무에 드는 시간은 아깝습니다.
- **LLM은 `.hwpx`를 다루지 못하지만 Markdown은 잘 다룹니다.** 두 세계를 잇는 브릿지만 있으면, Markdown으로 내용을 쓰고 원하는 스타일의 한글 문서로 내보내는 자동화가 가능합니다.
- **잘 만들어진 양식은 이미 조직마다 존재합니다.** 새 템플릿을 그릴 필요가 없습니다. 그 파일 한 부를 참고로 넘겨주면, 스타일이 그대로 복제된 `.hwpx`가 돌아옵니다.

모든 HWPX 케이스를 한 번에 커버하지는 못합니다. 수식·이미지 자동 임베드·복잡한 표 병합은 로드맵 단계이고, `.hwp` 레거시 바이너리의 **쓰기**는 지원하지 않습니다(읽기는 가능). 필요한 기능이나 고쳐야 할 부분이 보이면 [이슈](https://github.com/iamupd/hwp-skill/issues)나 PR로 알려주세요.

**핵심 가치**: **MIT** · **Python 단일 런타임** · **Claude Code·Cursor 원라인 통합** · 참고 문서의 스타일을 내 Markdown에 입히는 **클론 워크플로**.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

### 빌드 스택

[![Python][python-shield]][python-url]
[![lxml][lxml-shield]][lxml-url]
[![markdown-it-py][mdit-shield]][mdit-url]
[![OWPML][owpml-shield]][owpml-url]

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

### 지원 범위

| 포맷 | 읽기 | 쓰기 |
|---|---|---|
| `.hwpx` (HWPX / OWPML) | ✅ 제목·본문·표·불릿·굵게/기울임 | ✅ 템플릿 치환 · MD→HWPX · 스타일 클론 |
| `.hwp` (레거시 바이너리) | ✅ 의존성 없는 OLE 스캔 (본문 텍스트 추출) | ❌ (hwpx 쓰기로 대체) |

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- GETTING STARTED -->
## 시작하기

### 사전 요구 사항

- **Python 3.10+**, **Git**
- (선택) 한컴 기본 글꼴 — 생성한 HWPX를 한글 뷰어에서 동일하게 보려면

### 설치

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

### 업데이트

```bash
cd ~/.hwp-skill
git pull
python -m pip install --upgrade -e .
bash install.sh --reinstall-only   # Windows: powershell -File install.ps1 --reinstall-only
```

### 개발자용 설치

```bash
git clone https://github.com/iamupd/hwp-skill
cd hwp-skill
python -m pip install -e .
python skill/evals/run.py   # 6종 회귀 테스트
```

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- FEATURES -->
## 기능

**HWP/HWPX → Markdown**

한글 문서를 제목·표·불릿 구조를 보존한 Markdown으로 변환해 LLM이 읽을 수 있게 만듭니다.

```bash
python skill/scripts/to_markdown.py <file.hwp[x]>
```

**요약 전 변환·캐시**

Markdown 변환 결과를 원본 sha256으로 캐시해, 같은 문서를 다시 요약할 때 변환 비용을 건너뜁니다 (재요약 시 15× 이상 hit).

```bash
python skill/scripts/summarize_prepare.py <file.hwpx>
```

**Markdown → HWPX**

Markdown 원고를 한글에서 바로 열리는 `.hwpx` 파일로 내보냅니다.

```bash
python skill/scripts/md_to_hwpx.py <file.md> -o out.hwpx
```

**템플릿 `{{var}}` 채우기**

기존 `.hwpx` 양식의 `{{var}}` 플레이스홀더를 JSON 값으로 치환하고, 한글이 열 때 자간이 깨지지 않도록 라인 캐시를 자동 무효화합니다.

```bash
python skill/scripts/fill_template.py <tmpl.hwpx> -o out.hwpx --vars-json v.json
```

**참고 문서 스타일 클론**

참고 `.hwpx`의 폰트·여백·제목·글머리표 스타일을 그대로 가져와 내 Markdown 내용에 입힙니다.

```bash
python skill/scripts/clone_style.py <ref.hwpx> <content.md> -o out.hwpx
```

**스타일 템플릿 추출 (재사용)**

참고 문서에서 스타일만 뽑아 빈 `.hwpx` 템플릿으로 저장 — 여러 번 재사용할 때 `clone_style`의 앞 단계를 건너뜁니다.

```bash
python skill/scripts/analyze_style.py <ref.hwpx> -o style.hwpx
```

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- USAGE -->
## 사용 예 (Claude Code / Cursor)

### "이 한글 문서 마크다운으로 변환해줘"

가장 기본이 되는 시나리오입니다. 사용자가 `.hwp` 또는 `.hwpx`를 넘기면서 **Markdown 파일 자체가 필요한** 경우 — GitHub wiki 업로드, 블로그 포스팅, 다른 문서 시스템으로 옮기기, 또는 단순히 "한글이 없는 환경에서 읽고 싶다" — 모두 여기에 해당합니다.

1. `to_markdown.py`가 한글 파일을 파싱해 Markdown으로 변환합니다.
2. **구조 마크업이 그대로 보존**됩니다 — 제목 레벨(`#`/`##`), 표(`| ... |`), 불릿(`-`), **굵게**/*기울임*까지. 본문 텍스트만 뽑아오는 단순 추출과 다릅니다.
3. `.hwpx`는 표·제목 레벨까지 정확하게 잡아내고, 레거시 `.hwp`는 의존성 없는 OLE 스캔으로 본문 텍스트를 뽑아옵니다(구조 정확도는 `.hwpx` 경로가 더 높으므로 한글에서 `.hwpx`로 재저장할 수 있으면 그쪽을 권장).

### "이 한글 문서 요약해줘"

사용자가 `.hwpx`를 첨부하면 LLM은 바이너리를 직접 읽을 수 없습니다. 그래서 먼저 **구조를 보존한 Markdown**으로 변환해야 합니다.

1. `summarize_prepare.py`가 HWPX를 Markdown으로 변환 — 제목 레벨, 표, 불릿, 굵게/기울임이 모두 Markdown 문법으로 보존됩니다.
2. 변환 결과는 **원본 파일의 sha256으로 캐시**되므로, 같은 문서를 다시 요약할 때 변환 단계를 건너뜁니다(15× 이상 속도 차이).
3. LLM은 이 Markdown만 읽고 요약 — 원본 HWPX 바이트는 프롬프트에 들어가지 않아 토큰도 절약됩니다.

### "이 양식에 내용 채워서 문서 만들어줘"

사용자가 **기존 양식(`.hwpx`)** 과 **채울 값(JSON)** 을 주면, 양식을 그대로 두고 자리만 바꾸는 작업입니다. 단순히 XML 텍스트를 치환하면 한글에서 열 때 글자가 겹치거나 줄바꿈이 깨지는 "자간 깨짐" 현상이 생깁니다(HWPX가 문단마다 라인 메트릭을 캐싱하기 때문).

1. `fill_template.py`가 `{{var}}` 플레이스홀더를 JSON 값으로 치환합니다.
2. 치환이 일어난 문단의 `<hp:linesegarray>`(라인 레이아웃 캐시)를 **자동으로 무효화** — 한글이 문서를 열 때 캐시를 새로 계산하므로 자간 깨짐이 없습니다.
3. 결과 `.hwpx` 경로를 돌려주면, 사용자는 **한글·한컴뷰어·LibreOffice** 어디서든 바로 열어 확인할 수 있습니다.

### "이 기존 보고서의 스타일로 내 자료를 다시 뽑아줘"

별도의 템플릿을 만들 필요 없이, 이미 가지고 있는 **잘 만들어진 보고서 한 부**를 스타일 원본으로 쓰는 시나리오입니다(공문·품의서·연구보고서 등).

1. `clone_style.py`가 참고 `.hwpx`에서 **폰트·색상·페이지 여백·제목 스타일·글머리표 paraPr**을 모두 추출해 유지합니다.
2. 내 Markdown을 스캔하면서 **구조별로 스타일을 매핑**합니다:
   - `#`/`##` 제목 → 참고 문서의 "제목 1 / 개요 1" 스타일
   - `-` 불릿 → 참고의 BULLET paraPr (들여쓰기·글머리 기호 포함)
   - `**굵게**` → bold charPr
3. 결과 `.hwpx`는 참고 문서와 **시각적으로 동일한 모양**이지만 내용은 내 Markdown — 동료가 한글에서 직접 작성한 것과 구분되지 않습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- ROADMAP -->
## 로드맵

- [x] **v0.1** HWPX 읽기·쓰기·템플릿·요약 캐시 — Python 자립
- [ ] **v0.2** MD 리스트/표를 HWPX 네이티브 블록으로 생성, 플레이스홀더 확장(`{{#each}}`)
- [ ] **v0.3** 수식·각주 MD 매핑, 이미지 임베드 자동화
- [ ] **v0.4** `.hwp` 레거시 지원 재평가 (한컴 COM 우회 혹은 업스트림 변화 감시)

제안된 기능과 알려진 이슈는 [open issues](https://github.com/iamupd/hwp-skill/issues)에서 전체 목록을 확인할 수 있습니다.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- CONTRIBUTING -->
## 기여

오픈소스 커뮤니티가 배우고 영감을 주고받으며 무언가를 만들 수 있는 멋진 공간이 될 수 있는 건 **여러분의 기여** 덕분입니다. 어떤 기여든 **크게 환영합니다**.

더 나은 아이디어가 있다면 repo를 fork하고 pull request를 보내주세요. 간단히 "enhancement" 태그로 이슈를 열어주셔도 좋습니다. 프로젝트가 마음에 들면 **star**도 잊지 마세요!

1. 프로젝트를 fork합니다
2. 기능 브랜치를 만듭니다 (`git checkout -b feature/AmazingFeature`)
3. 변경 사항을 commit합니다 (`git commit -m 'Add some AmazingFeature'`)
4. 브랜치에 push합니다 (`git push origin feature/AmazingFeature`)
5. Pull Request를 엽니다

Good first issues:

- 추가 템플릿 (공문·기안문·품의서)
- 새 플레이스홀더 문법 (`{{#each}}`, `{{#if}}`)
- 한국어 ↔ 영어 README
- 수식·각주 매핑

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- LICENSE -->
## 라이선스

MIT 라이선스 하에 배포됩니다. 외부 프로젝트 코드를 복사하지 않고 자체 구현 + 공개 표준(KS X 6101 / OWPML)만 참고했으며, **상업 이용·수정·재배포 모두 자유**입니다. 자세한 내용은 [`LICENSE`](LICENSE)를 참조하세요.

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- CONTACT -->
## 문의

프로젝트 링크: [https://github.com/iamupd/hwp-skill](https://github.com/iamupd/hwp-skill)

이슈 트래커: [https://github.com/iamupd/hwp-skill/issues](https://github.com/iamupd/hwp-skill/issues)

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

- [KS X 6101 / OWPML](https://www.hancom.com/) — 한컴 공개 표준
- [lxml](https://lxml.de/) — XML 파싱
- [markdown-it-py](https://github.com/executablebooks/markdown-it-py) — Markdown 파싱
- [Claude Code](https://claude.com/claude-code)
- [Cursor](https://cursor.com)
- [Best-README-Template](https://github.com/othneildrew/Best-README-Template) — 이 README의 구조적 모델
- [Img Shields](https://shields.io)

<p align="right">(<a href="#readme-top">맨 위로</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[license-shield]: https://img.shields.io/github/license/iamupd/hwp-skill.svg?style=for-the-badge
[license-url]: https://github.com/iamupd/hwp-skill/blob/main/LICENSE
[ci-shield]: https://img.shields.io/github/actions/workflow/status/iamupd/hwp-skill/ci.yml?style=for-the-badge&label=CI
[ci-url]: https://github.com/iamupd/hwp-skill/actions
[stars-shield]: https://img.shields.io/github/stars/iamupd/hwp-skill.svg?style=for-the-badge
[stars-url]: https://github.com/iamupd/hwp-skill/stargazers
[issues-shield]: https://img.shields.io/github/issues/iamupd/hwp-skill.svg?style=for-the-badge
[issues-url]: https://github.com/iamupd/hwp-skill/issues
[claude-shield]: https://img.shields.io/badge/Claude%20Code-Skill-FF9E2F?style=for-the-badge
[claude-url]: https://claude.com/claude-code
[cursor-shield]: https://img.shields.io/badge/Cursor-Rule-3B82F6?style=for-the-badge
[cursor-url]: https://cursor.com
[python-shield]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[python-url]: https://www.python.org/
[lxml-shield]: https://img.shields.io/badge/lxml-0E7C86?style=for-the-badge
[lxml-url]: https://lxml.de/
[mdit-shield]: https://img.shields.io/badge/markdown--it--py-000000?style=for-the-badge
[mdit-url]: https://github.com/executablebooks/markdown-it-py
[owpml-shield]: https://img.shields.io/badge/OWPML-KS_X_6101-E4572E?style=for-the-badge
[owpml-url]: https://standard.go.kr
