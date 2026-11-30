# korean-prose

AI가 쓴 한글 글에서 번역투, 기계적 병렬, 상투적 결말 같은 "AI 티"를 찾아 고치는 Claude Code 플러그인입니다. 사실, 주장, 수치, 고유명사는 건드리지 않고 문체와 리듬만 손봅니다.

## 출처

[epoko77-ai/im-not-ai](https://github.com/epoko77-ai/im-not-ai)의 humanize-korean을 dstack용으로 포크했습니다. 기준 버전은 v2.4.8(커밋 `e9793d7`)이며 자세한 값은 [`UPSTREAM`](UPSTREAM)에 있습니다. 라이선스는 원본과 같은 MIT입니다([`LICENSE`](LICENSE)). 윤문 규칙, 분류 체계, 스크립트는 원본 그대로입니다.

## 설치

dstack 마켓플레이스를 먼저 추가한 뒤 설치합니다.

```
/plugin marketplace add <이 저장소의 owner>/dstack
/plugin install korean-prose@dstack
```

스크립트가 Python 3 표준 라이브러리만 쓰므로 `python3`이 PATH에 있어야 합니다.

## 스킬

| 명령 | 하는 일 |
|---|---|
| `/korean-prose:humanize-korean` | 본 윤문 스킬. "이 글 AI 티 없애줘"처럼 말로 불러도 발동합니다. |
| `/korean-prose:humanize` | 윤문 진입 명령. `--strict`를 주면 가장 꼼꼼한 경로로 고정합니다. |
| `/korean-prose:humanize-scan` | AI 티가 얼마나 있는지 재고, 고치면 어떻게 되는지 표본을 보여줍니다. |
| `/korean-prose:humanize-redo` | 가장 최근 윤문 결과를 다시 다듬습니다. 카테고리, 문단, 강도를 지정할 수 있습니다. |

`agents/`의 서브에이전트는 플러그인과 함께 설치됩니다. 윤문 중에 실제로 호출되는 것은 `humanize-monolith`, `humanize-diagnostician`, `humanize-finalizer` 세 개입니다.

이 플러그인에는 AI 워터마크 제거 기능이 없습니다. 이유는 원본 [CLAUDE.md](https://github.com/epoko77-ai/im-not-ai/blob/e9793d75a584169108906ee5f7332b27898efef4/CLAUDE.md)의 「AI 워터마킹에 대한 입장」에 있습니다.

## 원본에서 뺀 것

- Codex CLI, Gemini CLI, GitHub Copilot CLI용 포트와 매니페스트, 그리고 그 하네스를 가리키던 안내 문장
- `install.sh`·`update.sh` 설치 스크립트와 그 테스트. 설치는 플러그인 마켓플레이스로만 합니다.
- 부록 스킬 commit-ko와 그 린트 스크립트(`commit_msg_lint.py`, `check_commit_lexicon_ids.py`)
- 원본 저장소용 소셜 미리보기 이미지 생성 스크립트

## 테스트

네트워크나 모델 호출 없이 도는 회귀 테스트입니다. `test_humanize_live.py`는 `claude -p`로 실제 스킬을 돌리므로 따로 실행합니다.

```
cd tests
python3 -m pytest --ignore=test_humanize_live.py
```
