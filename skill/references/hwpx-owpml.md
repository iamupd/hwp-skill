# HWPX / OWPML 핵심 구조

HWPX는 **ZIP 패키지 + OWPML(XML)**. KS X 6101 표준. 이 문서는 스킬 구현에서 실제로 쓰는 만큼만 요약한다.

## ZIP 엔트리

```
mimetype                    ← STORED, 첫 번째 엔트리, 내용 "application/hwp+zip"
version.xml                 ← 한컴 앱/포맷 버전
META-INF/container.xml      ← rootfile 지정
META-INF/container.rdf      ← hasPart 관계
META-INF/manifest.xml       ← 패키지 매니페스트
Contents/content.hpf        ← OPF 스타일 메타데이터 + 매니페스트 + spine
Contents/header.xml         ← 스타일/글꼴/paraPr/charPr 정의 (refList)
Contents/section0.xml ...   ← 본문 섹션 (여러 개 가능)
settings.xml                ← (선택) 뷰 설정
Preview/PrvText.txt         ← (선택) 텍스트 미리보기
Preview/PrvImage.png        ← (선택) 이미지 미리보기
BinData/...                 ← (선택) 임베드된 이미지 등
Scripts/...                 ← (선택)
```

## 네임스페이스

모든 XML 파트는 다음 prefix를 선언해야 한다(미선언 시 한글 뷰어가 빈 페이지로 표시될 수 있음).

| prefix | URI |
|---|---|
| `hh` | `http://www.hancom.co.kr/hwpml/2011/head` |
| `hp` | `http://www.hancom.co.kr/hwpml/2011/paragraph` |
| `hp10` | `http://www.hancom.co.kr/hwpml/2016/paragraph` |
| `hs` | `http://www.hancom.co.kr/hwpml/2011/section` |
| `hc` | `http://www.hancom.co.kr/hwpml/2011/core` |
| `ha` | `http://www.hancom.co.kr/hwpml/2011/app` |
| ... | `_hwpx_io.NS` 참조 |

## 문단 구조

```xml
<hs:sec>
  <hp:p paraPrIDRef="2" styleIDRef="2">     ← heading 스타일
    <hp:run charPrIDRef="6">
      <hp:t>텍스트</hp:t>
    </hp:run>
    <hp:linesegarray>                        ← 저장 시 캐시된 줄 레이아웃
      <hp:lineseg textpos="0" vertpos="..." horzsize="..."/>
    </hp:linesegarray>
  </hp:p>
</hs:sec>
```

## 스타일 → Markdown 매핑 (to_markdown.py가 적용)

| 한글 스타일 | paraPr `<hh:heading>` | Markdown |
|---|---|---|
| 제목 1 | `type="OUTLINE" level="0"` | `# 제목` |
| 제목 2 | `type="OUTLINE" level="1"` | `## 제목` |
| 제목 N | `type="OUTLINE" level="N-1"` | `#` × N |
| 바탕글·본문 | `type="NONE"` | 일반 문단 |
| 글머리표 | `type="BULLET"` | `- 항목` |

글자 서식: `charPr`의 `<hh:bold/>` → `**굵게**`, `<hh:italic/>` → `*기울임*`.

## 표 구조

```xml
<hp:tbl rowCnt="2" colCnt="3">
  <hp:tr>
    <hp:tc>
      <hp:subList>
        <hp:p>...</hp:p>    ← 셀 안에도 문단
      </hp:subList>
    </hp:tc>
    ...
  </hp:tr>
</hp:tbl>
```

`to_markdown.py`는 각 `hp:tc`의 내부 `hp:p`들을 합쳐 하나의 셀 텍스트로 만들고, GFM 파이프 테이블로 출력한다.

## 스타일 ID 노트

한글의 "제목 1"은 내부적으로 "개요 1" 스타일에 매핑되며 ID는 문서에 따라 다를 수 있다. 고정 ID에 의존하지 말고 반드시 `paraPr`의 `heading[type,level]` 값으로 판별한다.
