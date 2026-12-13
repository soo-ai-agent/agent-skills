# agent-skills

여러 프로젝트가 함께 쓰는 에이전트 스킬 저장소입니다. 코드 스타일과 구조 관례도 `code-conventions` 스킬로 함께
관리하며, 스킬 본문은 특정 프로젝트의 이름을 언급하지 않습니다.

구조는 WikiSkill(경험/지식/스킬을 세 층으로 나누는 방식)을 따릅니다.

## 구조

```text
raw/                 실행 기록 원본. 한 번 쓰면 고치지 않습니다.
wiki/
  index.md           패턴 문서 목록
  logs.md            회차별 발견을 시간순으로 덧붙이는 기록
  skill-impact.md    스킬 수정안의 내용, 검증 결과, 채택 여부
  patterns/          실패 모드 하나 또는 성공 전략 하나를 담는 패턴 문서
skills/
  <그룹>/<이름>/SKILL.md    에이전트가 실제로 읽는 스킬
  <그룹>/<이름>/PURPOSE.md  이 스킬이 어떤 위키 패턴이나 출처에서 나왔는지
apply.sh             그룹의 스킬을 프로젝트의 .claude/skills 에 링크하는 스크립트
prompts/             위키 관리자, 스킬 제안자, 게이트, 전이 리뷰용 프롬프트
```

## 층마다 다른 규칙

| 층        | 누가 쓰나                   | 규칙                                           |
|-----------|-----------------------------|------------------------------------------------|
| `raw/`    | 실행한 에이전트(또는 사람)  | 덧붙이기만 하고 고치지 않습니다                |
| `wiki/`   | 위키 관리자                 | 리셋하지 않습니다. 기각된 수정안도 남깁니다    |
| `skills/` | 스킬 제안자, 게이트 통과 후 | 검증을 통과할 때만 고치고, 나빠지면 되돌립니다 |

- 일하는 에이전트는 `skills/` 만 읽습니다. `raw/` 와 `wiki/` 는 스킬을 만드는 쪽만 읽습니다.
- 스킬을 되돌려도 `wiki/` 는 그대로 둡니다.
- 스킬에는 특정 프로젝트의 이름과 특정 모델의 약점을 덮는 우회책을 담지 않습니다.
  꼭 필요하면 `PURPOSE.md` 의 "모델 한정 주의"에 따로 적습니다.

## 스킬 목록

스킬은 그룹 폴더로 나뉘고, 프로젝트는 필요한 그룹만 적용합니다.

| 그룹       | 스킬                       | 맡는 일                                                              |
|------------|----------------------------|----------------------------------------------------------------------|
| common     | `agentic-coding`           | 일하는 순서, 확인, 보고                                              |
| common     | `commit-convention`        | 커밋 메시지 형식, 커밋 단위, 커밋 전 검증                            |
| common     | `commit-splitting`         | 섞인 변경과 이미 만든 커밋을 역할별 커밋으로 나누기                  |
| common     | `markdown-style`           | Markdown 문서의 줄 길이, 줄바꿈, 목록, 표 형식                       |
| typescript | `principle-simplicity`     | 제 1원칙: 쉬운 낱말, 한 개념 한 낱말, 불필요한 분기와 주석 줄이기    |
| typescript | `principle-minimal-change` | 제 2원칙: 요청이 지목한 범위만 고치기, 리팩터링과 동작 변경 분리     |
| typescript | `principle-change-points`  | 제 3원칙: 고칠 곳을 한 곳으로 모으기, enum 분기의 빠짐 검사          |
| typescript | `principle-data-flow`      | 제 4원칙: 경계 양쪽의 자료형 일치, 단일 원본과 파생값                |
| typescript | `ts-types`                 | 타입 선언: `unknown`, `type`/`interface`, enum, `Record`             |
| typescript | `ts-narrowing`             | 분기에서 타입 좁히기, 판별 유니온, `never` 검사                      |
| typescript | `ts-generics`              | 제네릭, 유틸리티 타입, 조건부 타입                                   |
| typescript | `ts-project`               | 타입 검사, tsconfig, 타입 파일 위치                                  |
| react      | `code-conventions`         | 코드 스타일과 구조 관례. 다른 스킬과 어긋나면 이 스킬이 앞섭니다     |
| react      | `frontend-fundamentals`    | 변경하기 쉬운 코드의 4가지 기준(가독성, 예측 가능성, 응집도, 결합도) |
| react      | `layer-app-root`           | 루트 컴포넌트 `App.tsx` 에 둘 것과 다른 곳으로 보낼 것               |
| react      | `review-react`             | React 리뷰: Rules of React, 리렌더링, 렌더링 성능                    |
| react      | `ts-api`                   | 서버 통신: 요청/응답 타입, DTO, 오류 클래스                          |
| react      | `ts-react`                 | 컴포넌트와 훅의 타입, 상태 위치                                      |

## 외부 스킬

외부에서 관리하는 스킬은 복사하지 않고 링크만 둡니다. 각 프로젝트가 원본에서 직접 설치합니다.

| 스킬                         | 원본                                                                    | 설치                                                                                            |
|------------------------------|-------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| `vercel-react-native-skills` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | `npx skills add https://github.com/vercel-labs/agent-skills --skill vercel-react-native-skills` |

## 프로젝트에서 쓰는 법

저장소를 서브모듈로 붙이고, 쓸 그룹을 `apply.sh` 로 `.claude/skills` 에 링크합니다.

```bash
git submodule add https://github.com/soo-ai-agent/agent-skills .claude/agent-skills
```

```bash
.claude/agent-skills/apply.sh common typescript react
```

- `apply.sh` 는 프로젝트 최상위에서 실행합니다.
- 그룹의 스킬마다 `.claude/skills/<이름>` 링크를 만들고, 링크는 프로젝트에 커밋합니다.
- 프로젝트에 같은 이름의 실제 폴더가 있으면 그 스킬은 건너뜁니다.
- 프로젝트에만 해당하는 스킬은 `.claude/skills` 에 실제 폴더로 둡니다.

새로 클론한 뒤에는 서브모듈을 받아야 스킬이 보입니다.

```bash
git submodule update --init
```

스킬을 최신으로 올릴 때는 서브모듈을 갱신하고, 그룹에 스킬이 늘었으면 `apply.sh` 를 다시 실행한 뒤 프로젝트에 커밋합니다.

```bash
git submodule update --remote .claude/agent-skills
```

## 스킬을 고치는 순서

1. 실행 기록을 `raw/` 에 남깁니다.
2. 위키 관리자가 기록에서 패턴을 뽑아 `wiki/patterns/` 에 쓰고 `wiki/index.md`, `wiki/logs.md` 를 갱신합니다
   (`prompts/wiki-maintainer.md`).
3. 스킬 제안자가 위키를 근거로 수정안을 한 건 냅니다(`prompts/skill-proposer.md`).
4. 게이트를 통과하면 병합하고, 채택이든 기각이든 `wiki/skill-impact.md` 에 적습니다(`prompts/gate.md`).
5. 다른 모델이나 다른 팀으로 옮기기 전에 전이 리뷰를 합니다(`prompts/transfer-review.md`).

## 참고

- Tang et al., "WikiSkill: Compiling Agent Experience into Persistent Knowledge for Skill Evolution":
  <https://arxiv.org/abs/2608.27454>
- 구조와 프롬프트는 AX LABS 의 논문 리뷰를 따라 옮겼습니다:
  <https://theaxlabs.com/blog/wikiskill-paper-review-agent-skill-evolution>
