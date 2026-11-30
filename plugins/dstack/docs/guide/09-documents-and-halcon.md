# 9. 문서와 HALCON

실험 결과로 보고서를 쓰고, 기관 서식을 채우고, Markdown을 문서 파일로 바꾸고, HALCON을 조회하고, 한국어 글을 다듬는 방법입니다. 보고서에는 `korean-prose`가, 서식 채우기에는 `korean-prose`와 `easy-hwp`가 필요합니다. 둘 다 dstack과 함께 설치됩니다.

## 보고서 쓰기: Report

Report playbook은 버그 수정만큼 엄격합니다. 모든 숫자와 주장이 파일, 로그, 커밋 중 하나로 거슬러 올라가야 합니다. 요청에는 독자, 독자가 내릴 결정, 형식, 분량, 숫자의 출처를 적습니다.

```text
/dstack:mode 이번 주 조명 조건 실험 결과로 주간 보고서를 써 줘. 독자는 지도교수님이고 docx 2쪽. 숫자는 전부 logs/2026-11-24/에서 가져오고, 출처를 못 찾은 주장은 확인 필요로 표시해 줘.
```

1. 형식을 정합니다. 내가 지정한 형식이 우선입니다. 지정이 없으면 회의나 결정용은 `pptx`, 보고서나 보관용은 `docx`, 기관 지정 서식은 Form fill, 저장소 메모는 `md`입니다.
2. 증거를 모읍니다. 숫자는 `/dstack:benchmark-checklist`와 explain the number 원칙으로 검증하고, 주장마다 파일 경로, 로그 줄, 커밋을 붙입니다. 뒷받침할 수 없는 주장은 `확인 필요`로 표시하고 요약에서 뺍니다. 숫자, 출처, 결과를 지어내지 않습니다.
3. `요약`, `배경`, `방법`, `결과`, `고찰`, `다음 단계` 순서로 한국어 Markdown 초안을 씁니다. 숫자에는 단위와 조건을 붙입니다. 예: `p50 18.7 ms (1,000회, Release 빌드)`.
4. `korean-prose`의 humanize-korean 스킬로 다듬습니다. 결과는 `_workspace/<run_id>/final.md`에 생기므로 이 폴더는 커밋에서 뺍니다.
5. 다듬은 글에 숫자, 고유명사, 주장, 인과 관계가 모두 남았는지 대조합니다. 연구실 밖으로 나가는 문서는 `--strict`로 다듬어 의미 검사까지 거칩니다. 그다음 검증한 숫자를 직접 대조해 바뀐 부분은 초안 문구로 되돌립니다.
6. `/dstack:docgen`으로 변환한 뒤 파일을 다시 읽어 확인합니다.

답에는 출력 경로, 검증한 숫자와 출처, `확인 필요` 항목 전부가 담깁니다.

## 기관 서식 채우기: Form fill

기관이 정한 `.hwp`나 `.hwpx` 서식(신청서, 계획서, 보고서 양식)을 연구실 자료로 채웁니다. 원본은 절대 건드리지 않습니다.

```text
/dstack:mode 과제계획서.hwpx를 docs/plan-2027.md 내용으로 채워 줘. 원본은 건드리지 말고, 모르는 칸은 비워 둔 채 목록으로 알려 줘.
```

1. `easy-hwp:hwp-analyze`로 서식의 칸을 모두 찾고, 칸마다 글자 수 제한과 필수 여부를 적습니다.
2. 칸마다 출처와 값을 적은 대응표를 만듭니다.
3. 예산, 이름, 날짜, 과제 번호처럼 자료에 없는 사실은 지어내지 않고 비운 채 목록으로 알려 줍니다.
4. 칸마다 제한 안에서 초안을 쓰고 humanize-korean으로 다듬은 뒤, 길이를 다시 확인합니다.
5. 서식을 `<name>_filled.hwpx`로 복사하고 `easy-hwp:hwp-fill`로 복사본만 채웁니다.
6. 복사본을 다시 열어 모든 칸을 읽고 대응표와 비교합니다. 비었거나 잘렸거나 다르면 실패입니다.
7. 같은 서식을 또 채울 거라면 `easy-hwp:hwp-template`로 등록해 둡니다.

답에는 출력 경로, 채운 칸 수(`채운 수/전체`), 빈 칸과 그 이유가 담깁니다.

## Markdown을 문서 파일로: `/dstack:docgen`

[`/dstack:docgen`](../../skills/docgen/SKILL.md)은 다 쓴 Markdown을 `.docx`, `.pptx`, `.hwpx`, `.hwp`로 바꾸고 다시 읽어 확인합니다. 변환만 하므로 근거 수집부터 하려면 Report playbook을 씁니다. 변환한 파일은 손으로 고치지 않습니다. `.md`를 고치고 다시 변환합니다.

| 대상 | 명령 | 필요한 것 |
|---|---|---|
| `docx` | `md_to_docx.py report.md report.docx [--reference-doc lab.docx]` | pandoc, python-docx |
| `pptx` | `md_to_pptx.py report.md report.pptx [--template lab.pptx]` | python-pptx |
| `hwpx`, `hwp` | `md_to_hwp.py report.md report.hwpx` | Windows, 한/글, pyhwpx |

- 스크립트는 스킬 폴더의 `scripts/`에 있고 `python`으로 실행합니다. 보통은 에이전트가 실행합니다.
- 연구실 서식이 있으면 `md_to_docx.py --emit-reference lab.docx`로 기본 참조 문서를 뽑아 Word에서 스타일을 고친 뒤 `--reference-doc`으로 넘깁니다.
- `pptx`에서는 `#`이나 `##` 제목마다 슬라이드가 하나씩 생깁니다.
- 출력 파일이 Word, PowerPoint, 한/글에서 열려 있으면 파일 이름을 알려 주고 실패합니다. 닫고 다시 실행합니다.
- 확인은 `read_back.py <출력 파일>`로 합니다. 제목, 검증한 숫자, 표의 행이 모두 보이고 그림과 표의 수가 맞아야 통과입니다. 파일이 생겼다는 것만으로는 통과가 아닙니다.

## HALCON 오퍼레이터 찾기: `/dstack:halcon-operator`

[`/dstack:halcon-operator`](../../skills/halcon-operator/SKILL.md)는 오퍼레이터 하나의 레퍼런스를 이 PC에 설치된 HALCON 버전 기준으로 한국어로 정리합니다. 오퍼레이터 이름을 말하거나 HALCON 코드를 쓸 때 저절로 불립니다.

```text
/dstack:halcon-operator find_shape_model
```

- `$HALCONROOT/doc/html/reference/operators/`의 페이지를 읽습니다. 설치에 HTML 레퍼런스가 없으면 같은 버전의 MVTec 웹 레퍼런스를 봅니다.
- `HALCONROOT`가 없으면 프로젝트가 쓰는 버전을 물어봅니다. 예: `--version 24.11`.
- `HOperatorSet.FindShapeModel` 같은 .NET 이름은 `find_shape_model`로 바꿔 찾습니다.
- 답은 시그니처, 파라미터 표, 주요 제약, 사용 예시, 관련 오퍼레이터, 출처 순서입니다. 시그니처는 기억으로 쓰지 않고, 없는 이름이면 비슷한 이름을 제시합니다.

## HALCON 개념과 방법 묻기: `/dstack:halcon-guide`

[`/dstack:halcon-guide`](../../skills/halcon-guide/SKILL.md)는 설치된 HALCON 매뉴얼에서 방법과 개념을 찾아 답합니다. 매칭 방식 고르기, 1D와 2D 측정, 캘리브레이션, `HObject`와 `HTuple` 같은 인터페이스 질문에 씁니다. 저절로 불립니다.

HALCON 버전마다 처음 한 번은 로컬 캐시를 만들어야 합니다. Python 3.10 이상과 `pypdf`가 필요합니다.

```text
python "<halcon-guide 폴더>/scripts/build_index.py"
```

- `$HALCONROOT/doc/pdf`의 매뉴얼을 읽어 Windows에서는 `%LOCALAPPDATA%/dstack/halcon/<version>/`에 씁니다. 24.11 설치에서 매뉴얼 20권, 14 MiB, 약 75초가 걸렸습니다.
- 캐시는 MVTec의 저작물입니다. 저장소, 커밋, 공유 문서에 복사하지 마세요. 답에서 짧게 인용할 때는 매뉴얼과 쪽수를 밝힙니다.

```text
/dstack:halcon-guide 반사가 심한 금속 부품에서는 형상 매칭과 상관 매칭 중 무엇이 맞아?
```

## 한국어 글 다듬기: `korean-prose`

`korean-prose`는 dstack과 함께 설치되는 별도 플러그인이라 명령 앞에 `/korean-prose:`가 붙습니다. 내용은 한 글자도 바꾸지 않고 번역투, 기계적인 나열, 피동 남용 같은 AI 티만 고칩니다.

| 명령 | 하는 일 |
|---|---|
| `/korean-prose:humanize <텍스트 또는 파일>` | 윤문합니다. 끝에 `장르: 리포트`, `강도: 보수`, `--strict` 같은 옵션을 붙입니다 |
| `/korean-prose:humanize-scan` | 윤문할 가치가 있는지 먼저 잽니다. 파일을 만들지 않습니다 |
| `/korean-prose:humanize-redo` | 마지막 윤문을 2차로 다듬습니다. "번역투만 다시"처럼 범위를 줍니다 |

```text
/korean-prose:humanize docs/weekly-1127.md 장르: 리포트
```

mode는 이 윤문을 보고서, 서식, PR 본문 같은 한국어 문서에만 돌리고 채팅 답에는 돌리지 않습니다. 영어 글은 `/dstack:unslop`을 씁니다.

다음: [10. 내 것으로 만들기와 레시피](./10-make-it-yours.md)
