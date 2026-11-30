# 8. 원칙

dstack에는 원칙이 24개 있고, 하나하나가 `principle-*` 스킬입니다. 이 장에서는 원칙이 작동하는 방식을 설명하고 24개를 한 줄씩 정리합니다.

## 이름 하나가 통하는 이유

`/dstack:mode`의 본문에는 원칙 24개의 색인이 들어 있습니다. 색인 항목마다 그 원칙을 언제 적용하는지 적혀 있습니다. 작업 중에 어떤 원칙을 적용하게 되면 mode는 그 원칙의 스킬 파일을 끝까지 읽습니다. 답에는 결정에 영향을 준 원칙 이름과, 그 원칙 때문에 바뀐 선택이 함께 나옵니다. 이번 세션에서 실제로 읽은 원칙만 인용합니다.

그래서 원칙은 내가 직접 불러오는 대상이 아니라, 방향을 바꿀 때 이름을 대는 용도입니다. 이름 하나가 가리키는 규칙은 완결되어 있고, 에이전트가 이미 읽었거나 바로 읽을 수 있습니다. 문단 하나를 들여 설명할 때보다 방향이 더 정확하게 바뀝니다. 영어 이름을 그대로 한국어 문장에 넣으면 됩니다. 필요하면 `/dstack:principle-<이름>`으로 하나를 직접 불러올 수도 있습니다.

원칙 이름은 달려 있는데 바뀐 결정이 없다면, 이름만 대고 실제로 적용하지는 않았다는 뜻입니다. 그럴 때는 무엇이 바뀌었는지 되물으세요.

## 이름으로 방향 바꾸기

기존 어댑터 세 개 위에 네 번째를 덧붙이려 할 때:

```text
subtract before you add를 적용해. 안 쓰는 어댑터부터 지우고, 남은 것으로 설계해.
```

빌드가 통과했다고 성공이라고 할 때:

```text
prove it works를 적용해. 빌드 로그 말고 실제 검사 결과 파일을 열어서 보여 줘.
```

병렬 시도 두 개가 같은 브랜치에 쓰려 할 때:

```text
separate before serializing shared state. 시도마다 worktree를 따로 주고, 잠금은 쓰지 마.
```

같은 가정에 기댄 수정이 두 번 실패했을 때:

```text
attack the premise. 두 수정이 함께 믿은 가정을 적고, 다음 수정 전에 그 가정부터 직접 시험해 줘.
```

개선 수치를 보고서에 바로 넣으려 할 때:

```text
explain the number. 이 18% 개선이 무엇에 막혀 있는지, 다른 걸 잰 건 아닌지부터 확인해 줘.
```

## 24개 원칙

이름마다 해당 스킬 파일로 링크가 걸려 있습니다.

**핵심.** 얼마나 만들지, 언제 설계를 다시 생각할지 정합니다.

| 원칙 | 적용할 때와 하는 일 |
|---|---|
| [Laziness Protocol](../../skills/principle-laziness-protocol/SKILL.md) | diff 크기를 정하거나 추상화를 더하고 싶을 때. 삭제와 가장 작은 변경을 택합니다 |
| [Foundational Thinking](../../skills/principle-foundational-thinking/SKILL.md) | 로직을 쓰기 전에. 핵심 타입과 자료 구조, 뼈대와 기능의 순서, 동시에 움직이는 쪽이 공유하는 것을 먼저 정합니다 |
| [Redesign from First Principles](../../skills/principle-redesign-from-first-principles/SKILL.md) | 새 요구를 기존 설계에 넣을 때. 처음부터 있던 요구처럼 다시 설계합니다 |
| [Attack the Premise](../../skills/principle-attack-the-premise/SKILL.md) | 같은 가정을 공유한 수정이 두 번 이상 실패했을 때. 가정을 적고 직접 시험합니다 |
| [Subtract Before You Add](../../skills/principle-subtract-before-you-add/SKILL.md) | 추가, 리팩터링, 재작성의 순서를 정할 때. 군더더기를 먼저 지웁니다 |
| [Minimize Reader Load](../../skills/principle-minimize-reader-load/SKILL.md) | 따라가기 어려운 코드를 볼 때. 계층과 숨은 상태를 줄이고 한 곳에서만 부르는 래퍼를 접습니다 |
| [Outcome-Oriented Execution](../../skills/principle-outcome-oriented-execution/SKILL.md) | 단계가 있는 재작성과 이전 작업. 버릴 호환 상태를 지키지 않고 목표 구조로 수렴합니다 |
| [Experience First](../../skills/principle-experience-first/SKILL.md) | 기능 범위와 사용성의 트레이드오프. 구현 편의보다 사용자가 얻는 결과를 고릅니다 |
| [Exhaust the Design Space](../../skills/principle-exhaust-the-design-space/SKILL.md) | 전례 없는 상호작용이나 구조 결정. 경쟁하는 프로토타입 2~3개를 만들어 비교합니다 |
| [Build the Lever](../../skills/principle-build-the-lever/SKILL.md) | 사소하지 않은 모든 작업. 손으로 하지 말고 일을 하거나 증명하는 도구(스크립트, 생성기)를 만듭니다 |

**구조.** 상태와 경계를 어디에 둘지 정합니다.

| 원칙 | 적용할 때와 하는 일 |
|---|---|
| [Model the Domain](../../skills/principle-model-the-domain/SKILL.md) | 상태가 있거나 분기가 많은 로직. 흩어진 조건문 대신 상태 기계, 타입 모델, 표 같은 구조에 도메인을 담습니다 |
| [Boundary Discipline](../../skills/principle-boundary-discipline/SKILL.md) | 검증, 오류 처리, 프레임워크 어댑터를 연결할 때. 검사는 시스템 경계에 두고 내부 타입은 믿습니다 |
| [Type System Discipline](../../skills/principle-type-system-discipline/SKILL.md) | 타입이나 시그니처를 설계할 때. 잘못된 상태를 표현할 수 없게 하고, 외부 데이터는 경계에서 파싱합니다 |
| [Make Operations Idempotent](../../skills/principle-make-operations-idempotent/SKILL.md) | 충돌과 재시도 속에서 도는 명령이나 루프. 몇 번을 돌아도 같은 끝 상태에 닿게 합니다 |
| [Migrate Callers Then Delete Legacy APIs](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 옛 호출자가 남은 상태에서 새 내부 API를 들일 때. 옮기기와 삭제를 한 흐름에서 끝냅니다 |
| [Separate Before Serializing Shared State](../../skills/principle-separate-before-serializing-shared-state/SKILL.md) | 여러 주체가 같은 파일, 브랜치, 키에 쓸 수 있을 때. 잠그기 전에 공유부터 없앱니다 |

**검증.** 끝났다고 말할 근거를 정합니다.

| 원칙 | 적용할 때와 하는 일 |
|---|---|
| [Prove It Works](../../skills/principle-prove-it-works/SKILL.md) | 끝났다고 말하기 전에. 대리 지표나 "컴파일됨"이 아니라 실제 산출물로 확인합니다 |
| [Fix Root Causes](../../skills/principle-fix-root-causes/SKILL.md) | 디버깅할 때. 증상을 거슬러 올라가 처음 잘못된 곳에서 고칩니다. 방어 코드는 그 상태가 정당할 때만 수정으로 칩니다 |
| [Sequence Work into Verifiable Units](../../skills/principle-sequence-verifiable-units/SKILL.md) | 여러 단계의 작업과 커밋 순서. 확인으로 끝나는 작은 단위로 나누고, 하나를 확인한 뒤 다음으로 갑니다 |
| [Test Behavior, Not Implementation](../../skills/principle-test-behavior-not-implementation/SKILL.md) | 테스트를 쓰거나 고칠 때. 사용자가 관찰하는 동작을 검사해서, 내부만 바뀌면 계속 통과하게 합니다 |
| [Explain the Number](../../skills/principle-explain-the-number/SKILL.md) | 숫자를 재기 전, 그리고 믿거나 보고하기 전. 무엇이 그 숫자를 제한하는지, 다른 것을 잰 건 아닌지 밝힙니다 |

**위임.** 서브에이전트와 사람 사이에서 일을 나눕니다.

| 원칙 | 적용할 때와 하는 일 |
|---|---|
| [Guard the Context Window](../../skills/principle-guard-the-context-window/SKILL.md) | 큰 출력, 긴 파일, 반복 읽기로 컨텍스트가 찰 때. 덩어리는 서브에이전트에게 보내고 요약만 받습니다 |
| [Never Block on the Human](../../skills/principle-never-block-on-the-human/SKILL.md) | 되돌릴 수 있는 일에서 "해도 될까요?"를 묻고 싶을 때. 진행하고 결과를 보여 준 뒤 사람이 바로잡게 합니다 |

**메타.** 교훈을 남기는 방법입니다.

| 원칙 | 적용할 때와 하는 일 |
|---|---|
| [Encode Lessons in Structure](../../skills/principle-encode-lessons-in-structure/SKILL.md) | 같은 지시를 두 번째로 쓰고 있을 때. 글을 더 쓰지 말고 lint, 메타데이터, 실행 시 검사, 스크립트로 바꿉니다 |

다음: [9. 문서와 HALCON](./09-documents-and-halcon.md)
