# 한글 뷰어가 까다롭게 구는 함정들

HWPX를 프로그래밍 방식으로 만들 때 한컴 한글(또는 한쇼 뷰어)가 의외로 엄격하게 구는 지점들. 스킬 본체(`_hwpx_io.py`, `fill_template.py`)는 이들을 자동 처리하지만, 수동으로 XML을 만질 때는 직접 지켜야 한다.

## 1. `mimetype` — 첫 엔트리 + STORED

ZIP 내에서 `mimetype` 파일은:
- **첫 번째 엔트리**여야 한다
- 내용은 정확히 `application/hwp+zip`
- **STORED(비압축)** 으로 저장해야 한다 (DEFLATE로 넣으면 열 때 깨짐)

`_hwpx_io.write_hwpx()` 사용 시 자동 보장.

## 2. 루트 요소의 네임스페이스 선언

한글 뷰어는 섹션/헤더 XML 루트에 선언된 네임스페이스가 한 개라도 빠지면 **빈 페이지**로 렌더하거나 복구 모드로 열릴 수 있다. 선언 목록은 `_hwpx_io.NS` 참조. `fix_namespaces(xml_bytes)`로 누락분 자동 보충 가능.

## 3. `<hp:linesegarray>` 캐시 (가장 치명적)

`<hp:p>` 안의 `<hp:linesegarray>`는 **한글이 저장 시 계산해 둔 줄 레이아웃 캐시**다. 각 `<hp:lineseg>`에 다음이 들어있다:
```
textpos, vertpos, vertsize, textheight, baseline, spacing, horzpos, horzsize, flags
```
치환으로 문단의 텍스트 길이가 **크게 달라지면** 한글이 열 때 저장된 캐시를 그대로 쓰려고 시도해 다음 증상이 나타난다:

- **자간이 터져서 글자가 겹침** (긴 텍스트를 한 줄짜리 lineseg에 밀어 넣을 때)
- 일부 글자 잘림 / 페이지 너머 흘러넘침
- 빈 줄로 보이는 긴 구간

**해결**: 치환이 발생한 문단의 `<hp:linesegarray>` 안 `<hp:lineseg>` 자식을 **모두 제거**한다. wrapper는 남겨도 OK. 한글이 문서를 열 때 비어 있음을 감지하고 다시 계산한다.

```python
for lsa in xpath(para, 'hp:linesegarray'):
    for seg in list(lsa):
        lsa.remove(seg)
```

`fill_template.py`의 `_invalidate_linesegs()`가 이를 자동 수행.

## 4. 텍스트 노드 경계에 걸친 `{{var}}`

한글 에디터가 저장할 때 텍스트를 여러 `<hp:t>`/`<hp:run>`로 쪼갤 수 있다. `{{name}}`을 입력 중 커서 이동이나 서식 변경이 있었다면 `{{na` + `me}}`로 나뉜다. 이 경우 단순 정규식 치환이 실패한다.

**예방**: 템플릿 작성 시 토큰 `{{key}}`를 **한 번에 타이핑**한다. 서식을 적용하지 말고 평문으로.

**복구 전략(미래)**: `hp:p` 내 run 병합 → 치환 → 다시 분할. 현재 v0.1은 병합을 구현하지 않고 "토큰이 분리되어 있으면 치환 실패" 경고만 출력.

## 5. 스타일·폰트 ID는 문서별로 다르다

"제목 1"이 항상 styleIDRef=2인 것은 **아니다**. 문서마다 header.xml의 `<hh:styles>`에서 name→id 매핑을 다시 계산해야 한다. `paraPr`의 `<hh:heading type level>` 값이 유일하게 신뢰 가능한 판정 기준.

## 6. content.hpf의 `media-type`

`Contents/content.hpf`의 각 `<opf:item>`은 정확한 `media-type`을 가져야 한다:
- `.xml` → `application/xml`
- `.png` → `image/png`
- `.js` → `application/x-javascript ;charset=utf-16`

틀리면 한글은 "알 수 없는 포맷" 오류 또는 조용한 무시.
