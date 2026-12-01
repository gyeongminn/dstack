# 변경 기록

각 절의 제목은 `plugins/dstack/.claude-plugin/plugin.json`의 버전입니다. 같은 릴리스에서 `korean-prose`가 바뀌면 그 버전도 함께 적습니다.

## 0.1.3

- 새 스킬 `trend`: 주제를 주면 arXiv와 OpenAlex에서 최근 논문을 가져와 갈래별로 정리합니다
- `mode`: 서식 채우기와 보고서는 easy-hwp 같은 파일 형식 스킬보다 먼저 `mode`로 갑니다. delegate는 playbook을 다시 읽지 않고 공통 규칙만 읽습니다. 대화가 압축된 뒤에는 playbook을 다시 읽습니다
- `csharp`: `.slnx` 솔루션을 찾고, audit이 실패하면 0건이 아니라 오류로 알립니다
- `commit`: 커밋할 파일의 diff만 읽고, 비밀값은 grep으로 찾습니다
- `show-me-your-work`, `hillclimb`: 로그 스크립트를 절대 경로로 부르고, 로그 파일을 `decisions.tsv` 하나로 씁니다
- 스킬 작성 규칙: 고치기 전과 후를 실제로 실행해 비교합니다
- 저장소: `evals/dstack/` 평가 12건과 `tools/run_evals.py`, lint의 frontmatter·스킬 참조·unslop 단어 검사

## 0.1.2

`korean-prose` 2.4.8-dstack.2를 함께 냅니다.

- `mode`, `arena`, `swarm`, `figure-it-out`: `TodoWrite` 도구가 없는 하네스에서도 단계를 할 일 목록으로 관리합니다
- `korean-prose` 테스트: 한국어 Windows(cp949)에서 하위 프로세스 출력을 UTF-8로 읽습니다
- `korean-prose` live 테스트: 설치본이 아니라 저장소 작업본을 시험하고, 발화 표지 없는 인용을 보호 목록에서 뺐습니다

## 0.1.1

스모크 시험(setup, report, form-fill)에서 찾은 문제를 고쳤습니다.

- `docgen`의 `read_back.py`: pptx 표 내용을 출력하고, 표가 section 바로 아래에 있는 hwpx 서식도 읽습니다
- `form-fill`: 원문을 그대로 옮긴 칸은 윤문하지 않습니다
- `mode` Commits 규칙: 커밋 제목은 영어로 씁니다
- `docgen`: Windows에서 UTF-8로 읽고 쓰라는 안내를 추가했습니다

## 0.1.0

첫 릴리스입니다. pstack 0.15.43을 바탕으로 만들었습니다.

- 진입점 `mode`, playbook 19개, 원칙 24개, 도구 스킬, agent 2개
- 도메인 스킬: `halcon-operator`, `halcon-guide`, `csharp`, `commit`, `docgen`
- 연구실 문서용 playbook: `report`, `form-fill`
- `korean-prose` 2.4.8-dstack.1: humanize-korean 2.4.8 포크
- 의존성: `korean-prose`, `easy-hwp` 2.x
- 한글 사용 가이드 10장
