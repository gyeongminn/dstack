# 10. 내 것으로 만들기와 레시피

dstack을 내 방식에 맞추는 스킬, playbook 목록, 따라 쓸 프롬프트, 피할 함정을 모은 참조 문서입니다.

## 내 것으로 만들기

| 하고 싶은 일 | 쓸 것 | 동작 |
|---|---|---|
| 내 작업 습관을 개인 mode로 | [`/dstack:automate-me`](../../skills/automate-me/SKILL.md) | 이 작업 공간의 대화 기록에서 반복된 습관을 찾고, 선택형 질문 몇 개를 거쳐 `<handle>-mode` 스킬을 씁니다. 위치는 `.claude/skills/<handle>-mode/SKILL.md`, 개인용이면 `~/.claude/skills/<handle>-mode/`입니다. `/dstack:mode`와 함께 씁니다 |
| 끝난 세션의 교훈을 스킬에 반영 | [`/dstack:reflect`](../../skills/reflect/SKILL.md) | 대화에서 오래 유효할 교훈만 골라 수정 제안을 채택, 기각, 백로그로 나누고 승인을 기다립니다. 플러그인 캐시 안의 스킬은 고치지 않고, `.claude/skills/<skill>/`이나 `~/.claude/skills/<skill>/`로 복사해 사본을 고칩니다 |
| 이 저장소에서 반복되는 실수 막기 | [`/dstack:correct`](../../skills/correct/SKILL.md) | 두 번 이상 일어난 실수를 묶고, 구조, 타입, lint나 CI 검사, 테스트, 문서 순으로 가장 높은 수준에서 막습니다. 새 검사는 실제 지난 실수에서 실패하는지 증명합니다 |
| 새 스킬 쓰기 | `/dstack:mode <작업 흐름>용 스킬을 만들어 줘` | Authoring a skill playbook이 돕니다. 아래 참고 |
| 스킬 변경을 블라인드로 시험 | `/dstack:mode 이 스킬 변경을 eval playbook으로 시험해 줘` | Eval playbook이 돕니다. 아래 참고 |
| 모델이나 공용 규칙 바꾸기 | `~/.claude/rules/dstack-models.md`, `~/.claude/rules/dstack-rules.md` | 직접 고쳐도 됩니다. `/dstack:setup`을 다시 돌리면 공용 규칙은 덮어쓰기 전에 차이를 보여 줍니다 |

**Authoring a skill.** `SKILL.md` 머리말에는 `name`과 `description`을 씁니다. 스킬은 `description`을 보고 불리므로 언제 쓰는 스킬인지 적습니다. 저절로 불려야 하는 스킬이 아니면 `disable-model-invocation: true`를 넣습니다. 지시문은 영어로, 사람이 읽는 문서는 한국어로 씁니다. 참조한 파일이 있는지, 스킬 사이 링크가 맞는지 확인하고, dstack 스킬이면 `python tools/lint.py <스킬 폴더>`의 지적을 모두 고칩니다. 마지막 단계는 PR 초안입니다.

**Eval.** 후보에게는 평범한 사용자 요청처럼 보이는 프롬프트 하나만 줍니다. 후보가 보는 폴더, 파일, 프롬프트에는 `eval`, `test`, `judge`, `benchmark` 같은 말을 넣지 않고, 다른 후보가 있다는 것도 알리지 않습니다. 서로 다른 모델의 후보 N명이 각자 폴더에서 같은 프롬프트로 일하고, 다른 계열의 심사자 한 명이 이름을 가린 결과를 채점합니다. 후보가 어떤 파일을 실제로 읽었는지는 자기 보고가 아니라 대화 기록으로 확인합니다. 결론은 채택 여부에 대한 추천입니다.

스킬이 엉뚱하게 동작하면 기능 작업 중에 고치지 말고 따로 고치세요. 기능 변경에 섞인 스킬 수정은 리뷰에서 눈에 띄지 않고 평가할 수도 없습니다.

## playbook 목록

playbook은 `/dstack:mode` 안의 단계 목록이라 따로 명령이 없습니다. 작업을 설명하면 mode가 알맞은 것을 고릅니다. 파일은 [`skills/mode/playbooks/`](../../skills/mode/playbooks/)에 있습니다.

| playbook | 쓰이는 때 |
|---|---|
| Investigation | 코드에 관한 질문에 출처를 달아 읽기 전용으로 답할 때 |
| Bug fix | 증상을 재현하고 근본 원인을 고쳐 검증할 때 |
| Perf issue | 느린 작업을 측정한 기준선에 맞춰 고칠 때 |
| Hillclimb | 지표 하나를 목표까지 한 번에 하나씩 바꿔 가며 올릴 때 |
| Runtime forensics | 살아 있는 프로세스의 폭주, 누수, 멈춤을 진단할 때 |
| Trace forensics | 이미 있는 트레이스, 덤프, 로그로 다시 실행하지 않고 진단할 때 |
| Feature | 새 동작을 넣을 때 |
| Refactoring | 동작은 그대로 두고 구조를 바꿀 때 |
| Prototype | 버릴 시제품으로 설계 갈림길을 정할 때 |
| Output parity | 두 구현의 결과가 허용 오차 안에서 같음을 증명할 때 |
| Authoring a skill | 스킬을 쓰거나 고칠 때 |
| Eval | 스킬이나 프롬프트 변경을 블라인드로 시험할 때 |
| Autonomous run | 작업 하나를 확인할 수 있는 끝까지 멈추지 않고 몰 때 |
| Session pickup | 다른 채팅이나 브랜치의 작업을 이어받을 때. "이 브랜치를 이어받아 줘" |
| Pause safely | 새 에이전트가 이어받을 수 있게 깔끔히 멈출 때. "pause safely" |
| Multi-phase plan | 단계별 계획만 쓰고 구현하지 않을 때 |
| Drafting a PR | 커밋 단위와 한국어 PR 본문을 파일로 쓸 때. "PR 초안 써 줘" |
| Report | 연구실 근거로 한국어 보고서나 발표 자료를 만들고 다시 읽어 확인할 때 |
| Form fill | 기관 `.hwp`, `.hwpx` 서식을 복사본에 채우고 다시 읽어 확인할 때 |

## 레시피

경로, 스킬, 완료 기준은 내 상황에 맞게 바꿔 쓰세요.

이해하기:

```text
/dstack:mode 이 이슈 스레드를 읽고, 근본 문제를 네 말로 쉽게 다시 설명해 줘.
/dstack:mode 바코드 인식 실패가 왜 오후에만 몰리는지 조사해 줘. 아는 것, 쓴 데이터, 가장 유력한 가설을 정리해 줘. 코드는 아직 고치지 마.
/dstack:how로 이미지 획득 모듈을 이해하고, /dstack:why로 최근에 왜 깨졌는지 알아봐 줘.
```

만들기:

```text
/dstack:mode 결과 저장 시 가끔 같은 행이 두 번 기록된다. 먼저 재현하고, 고친 다음 검증해 줘.
/dstack:mode 측정 CLI에 --json 옵션을 추가해 줘. 지금의 텍스트 출력은 바이트 단위로 그대로여야 해. 둘 다 검증해 줘.
/dstack:mode 결함 분류기의 전처리를 한 모듈로 모아 줘. 동작은 하나도 바뀌면 안 돼. 지금 출력을 먼저 기록하고, 끝난 뒤 그대로인지 증명해 줘.
```

설계와 계획:

```text
/dstack:mode 검사 결과 뷰어의 레이아웃 안을 몇 가지 프로토타입으로 만들어 줘. 비교할 수 있게 스크린샷을 찍어 줘.
/dstack:mode 이 설계를 계획으로 바꿔 줘. 검증할 수 있는 작은 PR 단위로 나누고, 단위마다 검증 단계를 붙여 줘.
```

리뷰와 마무리:

```text
/dstack:interrogate 브랜치 전체를 의심하면서 봐 줘. 아직 아무것도 바꾸지 마.
/dstack:commit
/dstack:mode PR 초안을 써 줘. 커밋 단위는 작게 순서대로 나누고, 본문에 증거를 넣어 줘.
```

자리를 비웠다 돌아올 때:

```text
/dstack:mode 자러 간다. main에서 새 worktree를 따서 <목표>를 진행해 줘. 완료는 <확인>이야. 결정 기록을 남겨 줘. 커밋할 때 나한테 묻지 마. 끝날 때까지 /loop로 돌려. 몇 시간 해 봐도 정말 막히면 멈추고 이유를 정리해 줘.
/dstack:show-me-your-work 어젯밤에 한 일을 정리해 줘.
/dstack:reflect 이번에 배운 걸 남겨서 다음 실행이 같은 실수를 하지 않게 해 줘.
```

레시피는 `/dstack:help`의 [`references/recipes.md`](../../skills/help/references/recipes.md)에 더 있고, 한 줄로 방향을 바꾸는 말은 [`references/prompting.md`](../../skills/help/references/prompting.md)에 있습니다.

## 함정

- **프롬프트에 스킬 순서를 적기.** playbook이 정한 순서가 뒤섞입니다. 목표와 제약을 적고, 스킬 이름은 선택 하나를 바꿀 때만 씁니다.
- **막연한 완료 조건.** "더 좋게 해 줘"로는 `/loop`가 무엇을 확인할지 알 수 없습니다. 통과와 실패가 갈리는 명령이나 산출물을 줍니다.
- **원인 짐작부터 말하기.** 에이전트가 내가 가리킨 곳만 뒤집니다. 문제를 먼저 다시 설명하게 하고 나서 짐작을 말합니다.
- **첫 설계를 그대로 받기.** 프로토타입이나 `/dstack:architect`로 증거를 보고 고릅니다.
- **한 worktree에서 병렬 에이전트 돌리기.** 서로 덮어써서 누가 무엇을 바꿨는지 알 수 없습니다. 시도마다 worktree를 따로 요청합니다.
- **믿기 전에 루프부터 돌리기.** 스스로 검증하지 못하는 루프는 확인 안 된 작업만 늘립니다. 검증 스킬부터 갖춥니다.
- **검증하지 않은 숫자를 믿기.** 데워진 캐시나 건너뛴 코드 경로가 있지도 않은 속도 향상을 만들어 냅니다. `/dstack:benchmark-checklist`를 먼저 돌립니다.
- **같은 실수를 채팅에서 매번 고치기.** 채팅에서 바로잡은 것은 그때 한 번만 통합니다. `/dstack:correct`로 저장소를 바꿉니다.
- **커버리지에 `/dstack:arena` 쓰기.** arena는 같은 지시를 반복해 최선을 합칩니다. 조각을 나눠 확인하려면 `/dstack:swarm`을 씁니다.
- **커밋이나 PR이 없다고 놀라기.** 커밋은 요청했을 때만 하고, PR은 초안 파일만 씁니다. "커밋하면서 진행해"라고 적고, PR은 초안 파일로 직접 엽니다.
- **새 설정이 바로 적용되길 기대하기.** `/dstack:setup`이 쓴 규칙은 새 세션부터 적용됩니다.
- **`auto`를 모델 이름으로 여기기.** `auto`와 `inherit-parent`는 모델을 지정하지 않고 채팅 모델을 그대로 쓰라는 뜻입니다.
- **빌드 통과를 성공으로 받기.** 실제 명령, 조작 흐름, 저장된 값, 프로파일을 요구합니다.
- **`SKILL.md`를 손으로 대충 쓰기.** Authoring a skill playbook으로 쓰면 링크 확인과 lint까지 거칩니다.

안내서는 여기까지입니다. 건너뛰고 왔다면 [1장](./01-setup.md)으로 돌아가 실제 작업을 하나 돌려 보세요. 습관은 읽기만 해서는 붙지 않고, 써 봐야 붙습니다.

[안내서 차례로 돌아가기](./README.md)
