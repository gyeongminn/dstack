# 1. 설치와 설정

이 장에서는 dstack을 설치하고, 역할마다 쓸 모델을 고르고, 첫 작업을 하나 실행합니다. 끝나면 `~/.claude/rules/`에 규칙 파일 두 개가 생기고, 새 세션에서 `/dstack:mode`를 쓸 수 있습니다.

## 준비물

Claude Code가 있으면 시작할 수 있습니다. 아래 도구는 해당 기능을 쓸 때만 필요하니 나중에 설치해도 됩니다.

| 기능 | 필요한 것 |
|---|---|
| `/dstack:csharp` | PowerShell 7, .NET SDK 6 이상, (선택) JetBrains ReSharper GlobalTools |
| `/dstack:halcon-operator`, `/dstack:halcon-guide` | HALCON 설치와 `HALCONROOT` 환경 변수 |
| `/dstack:docgen` | Python 3.10 이상. docx에는 pandoc과 python-docx, pptx에는 python-pptx |
| 서식 채우기 (`easy-hwp:hwp`) | Node.js |
| `/dstack:trend` | Python 3.10 이상, 인터넷 연결(arXiv, OpenAlex) |
| 한글 문서 새로 만들기 | Windows, 한/글, pyhwpx |

## 1단계. 마켓플레이스 두 곳을 추가하고 설치하기

Claude Code 채팅에 세 줄을 차례로 입력합니다.

```text
/plugin marketplace add nathankim0/easy-hwp
/plugin marketplace add gyeongminn/dstack
/plugin install dstack@dstack
```

`dstack`을 설치하면 `korean-prose`와 `easy-hwp`가 의존성으로 함께 설치됩니다. `easy-hwp`는 다른 마켓플레이스에 있으므로 첫 줄을 먼저 실행해야 합니다.

설치가 끝나면 `/` 메뉴에 `/dstack:mode`, `/korean-prose:humanize`, `/easy-hwp:hwp`가 보입니다. 보다시피 플러그인 명령 앞에는 플러그인 이름이 붙습니다.

## 2단계. `/dstack:setup` 실행하기

```text
/dstack:setup
```

[`/dstack:setup`](../../skills/setup/SKILL.md)은 한국어로 몇 가지를 차례로 묻습니다.

1. 쓸 수 있는 모델을 확인합니다. 후보는 `opus`, `fable`, `sonnet`, `haiku`입니다.
2. 추론 예산을 묻습니다. `large`는 xhigh, `medium`은 high, `small`은 medium입니다. `large`가 스킬 기본값과 같습니다.
3. 역할별 모델 표를 보여 주고, 그대로 쓸지 일부를 바꿀지 묻습니다.
4. `~/.claude/rules/dstack-models.md`를 씁니다.

`large`를 고르고 표를 그대로 받으면 아래 파일이 생깁니다. 맨 위의 설명 주석 두 줄은 뺐습니다.

```text
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: fable high, opus high, sonnet high
arena cross-judge pool: fable high, opus high
swarm workers: opus high
interrogate reviewers: fable high, opus high, sonnet high
```

각 줄이 맡는 일은 이렇습니다.

| 역할 | 쓰이는 곳 |
|---|---|
| `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb` | 각 playbook에서 코드를 맡는 서브에이전트 |
| `judgment and prose` | 판단과 글쓰기 |
| `arena runners`, `interrogate reviewers` | 검토와 설계 패널. 항목 하나당 서브에이전트 하나가 돌므로 목록 길이가 인원수입니다 |
| `arena cross-judge pool` | arena 심사자. 지금 채팅 모델과 계열이 다른 첫 항목이 심사하므로 선호하는 순서로 적습니다 |
| `swarm workers` | swarm 워커, 단순한 기계적 수정, 검증 |

값을 `inherit-parent`나 `auto`로 두면 그 역할은 지금 채팅의 모델로 돕니다. 두 값은 뜻이 같습니다. 모든 역할은 Claude 모델로만 실행됩니다. 패널 밖에서 Fable을 쓰는 때는 내가 이번 작업에 Fable을 지정했거나 같은 지시로 `opus xhigh`가 두 번 실패했을 때뿐입니다.

## 3단계. 공용 작업 규칙 받기

모델 규칙을 쓴 뒤 `/dstack:setup`은 `~/.claude/rules/dstack-rules.md`를 쓸지 한 번 묻습니다. 이 파일에는 규칙 아홉 줄이 들어갑니다.

- 주변 코드의 이름, 관용구, 구조를 따릅니다.
- diff는 작게, 커밋 하나에 관심사 하나만 담습니다.
- 주석은 읽기 어려운 곳에만, 이유만 적습니다.
- 신뢰 경계의 입력 검증, 데이터 손실을 막는 오류 처리, 보안, 접근성은 단순화하지 않습니다.
- 커밋은 요청받았을 때만 `/dstack:commit`으로 합니다. push, merge, PR 생성은 하지 않습니다.
- 비밀 값과 `.claude/settings.local.json` 같은 로컬 설정은 커밋하지 않습니다.
- 에이전트가 쓴 문서나 보고서는 요청받지 않으면 커밋하지 않습니다.
- 사용자가 정할 갈림길에서는 정리된 세부 내용, 한 줄 요약, 질문 순서로 묻습니다.
- 컨텍스트 창을 가볍게 유지합니다.

이 규칙은 dstack 작업뿐 아니라 모든 프로젝트의 모든 세션에 적용됩니다. 이미 파일이 있는데 내용이 다르면 `/dstack:setup`이 차이를 보여 주고 덮어쓸지 묻습니다. `~/.claude/CLAUDE.md`에 같은 규칙이 있으면 그 사실도 알려 줍니다.

두 파일은 내 것입니다. 직접 고쳐도 되고 지우면 그 규칙이 꺼집니다. `dstack-models.md`를 지우면 모든 역할이 기본 모델로 돌아갑니다.

## 4단계. 검증 스킬 제안에 답하기

프로젝트의 `.claude/skills/`에 `verify-*` 스킬이 없으면 마지막에 `/dstack:create-verification-skill`로 하나 만들지 묻습니다. 검증 스킬이 있으면 에이전트가 사용자처럼 앱을 실행해서 변경이 동작하는지 스스로 증명합니다. 없으면 결과를 내가 손으로 확인해야 합니다.

앱이 있는 프로젝트라면 "예"를 고르세요. 나중에 직접 실행해도 됩니다. 자세한 내용은 [6. 검증과 PR 초안](./06-verify-and-draft.md)에 있습니다.

## 5단계. 새 세션 시작하기

규칙 파일은 새 세션부터 적용되니 지금 채팅을 닫고 새 세션을 엽니다. `/dstack:setup`을 다시 실행하면 내가 고른 모델은 그대로 두고 추론 수준만 새 예산에 맞춥니다.

## 6단계. 첫 작업 실행하기

작지만 실제로 필요한 일을 하나 고르고, 동료에게 말하듯 적습니다.

```text
/dstack:mode 측정 결과 내보내기 명령에 --json 옵션을 추가해 줘. 지금의 CSV 출력은 바이트 단위로 그대로여야 해. 둘 다 검증해 줘.
```

먼저 에이전트가 목표와 가장 작은 변경을 다시 말합니다. 이어서 할 일 목록이 Feature playbook의 단계로 채워집니다. 이 흐름은 다음 장에서 차례로 따라가 봅니다.

## 저절로 불리는 스킬

설치한 뒤에는 코드 작업과 연구실 문서 작업에서 `mode`가 저절로 불립니다. `halcon-operator`, `halcon-guide`, `csharp`, `commit`, `trend`도 작업에 필요하면 알아서 불립니다. `setup`만은 내가 그 말을 해야 불립니다. 나머지 스킬은 내가 입력하거나 `/dstack:mode`가 단계에서 읽을 때 쓰입니다.

## 비용 줄이기

dstack은 서브에이전트와 검토 패널에 토큰을 더 씁니다. 줄이는 방법은 이렇습니다.

- `/dstack:setup`을 다시 실행해 더 작은 예산이나 `sonnet`, `haiku` 같은 저렴한 모델을 고릅니다.
- 역할을 `auto`로 두어 채팅 모델로 돌립니다.
- 패널 목록을 줄입니다. 항목 하나가 서브에이전트 하나입니다.
- 엄밀함이 필요한 작업에만 `/dstack:mode`를 씁니다. 간단한 질문에는 필요 없습니다.

다음: [2. mode로 작업 시작하기](./02-mode.md)
