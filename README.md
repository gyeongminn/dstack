# dstack

연구실 업무를 위한 Claude Code 플러그인입니다. 코드 작업, HALCON 머신비전, 한글 보고서와 서식 작성을 하나의 진입점 `/dstack:mode`로 처리합니다.

## 출처

dstack은 [pstack](https://github.com/cursor/plugins/tree/main/pstack)(Lauren Tan, MIT)을 바탕으로 만든 오마주입니다. pstack 0.15.43을 한 번 가져와 검토한 뒤 독립적으로 고쳐 왔습니다. 원본의 playbook·원칙·도구 스킬 구조는 대부분 따르되 Claude Code 전용으로 바꿨고, 연구실 업무에 맞는 도메인 스킬을 더했습니다. 원 저작권 표기는 [LICENSE](LICENSE)에 그대로 있습니다.

`korean-prose` 플러그인은 [humanize-korean](https://github.com/epoko77-ai/im-not-ai)(epoko77-ai, MIT)을 포크한 것입니다. 기준 버전은 [`plugins/korean-prose/UPSTREAM`](plugins/korean-prose/UPSTREAM)에 적혀 있습니다.

## 설치

```text
/plugin marketplace add nathankim0/easy-hwp
/plugin marketplace add gyeongminn/dstack
/plugin install dstack@dstack
```

`dstack`을 설치하면 `korean-prose`와 `easy-hwp`가 의존성으로 함께 설치됩니다. `easy-hwp`는 다른 마켓플레이스에 있어서 첫 줄부터 실행해야 합니다.

설치한 뒤 `/dstack:setup`을 한 번 실행하세요. 역할별 모델과 추론 예산을 고르면 `~/.claude/rules/`에 규칙 파일을 쓰고, 이 규칙은 새 세션부터 적용됩니다.

## 사용법

작업을 시작할 때는 `/dstack:mode` 다음에 목표와 완료를 확인할 방법을 적습니다.

```text
/dstack:mode 검사 결과 저장 시 가끔 행이 두 번 기록된다. 먼저 재현하고, 고치고, 검증해 줘.
```

`mode`는 요청에 맞는 playbook을 골라 단계를 할 일 목록에 옮기고, 단계마다 필요한 스킬과 원칙을 불러 씁니다. 어떤 스킬을 쓸지 모르겠으면 `/dstack:help`에 물어보세요.

## 구성

| 층 | 내용 |
|---|---|
| 진입점 | `mode`: 작업을 playbook으로 보냅니다 |
| playbook | 조사, 버그 수정, 성능, hillclimb, 기능, 리팩터링, 프로토타입, 결과 동등성, 보고서, 서식 채우기, PR 초안 등 19개 |
| 원칙 | `principle-*` 24개. 판단이 갈릴 때 쓰는 기준이고, 이름을 불러 작업 방향을 바꿀 수 있습니다 |
| 도구 스킬 | architect, arena, swarm, interrogate, how, why, teach, tdd, benchmark-checklist, blast-radius, create-verification-skill 등 |
| 도메인 스킬 | `halcon-operator`, `halcon-guide`, `csharp`, `commit`, `docgen`, `trend` |

## 기본 정책

- 사용자가 요청한 경우에만 커밋합니다. push, merge, PR 생성은 하지 않고, PR은 본문 초안 파일만 씁니다.
- 커밋 메시지는 `type: subject` 한 줄입니다. 타입은 `feat`, `fix`, `refactor`, `chore`, `style`, `test`만 씁니다.
- 지시문은 영어로, 사람이 읽는 문서와 답변은 한국어로 씁니다.
- 모든 역할은 Claude 모델로 실행됩니다.

## 필요 환경

| 기능 | 필요한 것 |
|---|---|
| `csharp` | PowerShell 7, .NET SDK, (선택) JetBrains ReSharper GlobalTools |
| `halcon-operator`, `halcon-guide` | HALCON 설치와 `HALCONROOT` 환경 변수 |
| `docgen` (docx, pptx) | Python 3, pandoc, python-docx, python-pptx |
| 서식 채우기 (easy-hwp 2.x) | Node.js |
| `trend` | Python 3.10 이상, 인터넷 연결(arXiv, OpenAlex) |
| 한글 문서 새로 만들기 | Windows, 한/글 프로그램, pyhwpx |

HALCON 매뉴얼은 저장소에 들어 있지 않습니다. `halcon-guide`는 각자 설치한 HALCON의 매뉴얼로 로컬 색인을 만들어 씁니다.

## 업데이트

새 버전이 나오면 터미널에서 아래 두 줄을 실행한 뒤 Claude Code를 다시 시작하세요.

```text
claude plugin marketplace update dstack
claude plugin update dstack@dstack
```

 바뀐 내용은 [CHANGELOG.md](CHANGELOG.md)에 있습니다.

## 릴리스 방법 (유지보수자용)

Claude Code는 설치한 플러그인을 버전 번호로 캐시합니다. 버전을 올리지 않고 내용만 바꾸면 이미 설치한 사람에게는 반영되지 않습니다.

1. 바뀐 플러그인의 `.claude-plugin/plugin.json`에서 `version`을 올립니다. 기존 동작을 깨면 두 번째 자리, 고치거나 더하기만 하면 세 번째 자리를 올립니다.
2. [CHANGELOG.md](CHANGELOG.md)에 그 버전의 절을 추가합니다.
3. 검사 세 가지를 통과시킵니다.

   ```text
   python tools/lint.py
   python tools/check_version.py
   claude plugin validate . --strict
   ```

4. PR을 병합한 뒤 `main`에 `v<버전>` 태그를 달고 태그를 push합니다.

## 라이선스

[MIT](LICENSE). pstack과 humanize-korean의 원 저작권 표기를 유지합니다.
