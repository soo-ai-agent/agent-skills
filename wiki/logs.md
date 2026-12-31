# 진화 로그

회차별 발견을 시간순으로 덧붙입니다. 지난 기록은 고치지 않습니다.

## 2026-12-06

- 저장소를 만들고 스킬 13개를 외부 자료와 프로젝트 관례에서 옮겨 온 초기 상태로 넣었습니다.
- 아직 `raw/` 기록과 패턴 문서가 없어, 각 스킬의 `PURPOSE.md` 는 위키 패턴 대신 출처를 적고 있습니다.

## 2026-12-21

- 여러 팀이 스킬을 함께 쓰면 같은 스택을 다른 이름으로 부르게 되어, 맨 위에 `vocabulary.yml`(용어집)을 두었습니다.
  용어, 상위 용어(`is-a`), 다른 이름(`aliases`), 프로젝트에서 알아보는 근거(`detect`)만 담습니다.
- OWL 이나 그래프 DB 는 쓰지 않았습니다. 필요한 관계가 상위, 다른 이름 두 가지뿐이라 YAML 과 검사 스크립트로 충분합니다.
  관계가 늘거나 기계 추론이 필요해지면 그때 옮깁니다.
- 스킬은 `applies-to` 에 용어집의 용어만 적습니다. 적지 않으면 그룹 이름을 용어로 봅니다.
  kotlin 그룹의 Spring 전용 스킬 17개는 `kotlin-spring`, React Native 전용 스킬 20개는 `react-native` 로 적었습니다.
- `scripts/check_vocabulary.py` 와 PR 검사(`check-vocabulary.yml`)가 없는 용어, 다른 이름 사용, 순환을 막습니다.
- 남은 과제: `java-spring` 스킬이 아직 없습니다. 엔진은 그룹 단위로 싣기 때문에, React 웹 프로젝트도
  React Native 전용 스킬이 든 react 그룹을 통째로 받습니다.
- 평가 사례를 스킬과 함께 공유하려고 맨 위에 `evals/<스킬>/` 을 두었습니다. 첫 사례는 샌드박스의 `code-reviewer` 5건입니다.
  스킬 폴더 안이 아니라 밖에 둔 까닭은, 스킬 폴더가 통째로 에이전트에 실려 채점 기준이 보이기 때문입니다.
  검사 스크립트가 없는 스킬을 가리키는 사례 폴더와 빈 사례 폴더를 막습니다.

## 2026-12-23

- React 웹 프로젝트가 React Native 전용 스킬까지 받던 문제를 풀려고 `react-native` 그룹을 새로 만들었습니다.
  react 그룹의 스킬 24개 중 21개를 옮기고, 웹과 함께 쓰는 `frontend-fundamentals`, `review-react`, `ts-api` 만 남겼습니다.
- `ts-react` 는 이름과 달리 `StyleProp`, `TouchableOpacity` 같은 React Native 타입을 정하고 있어 함께 옮겼습니다.
- 스킬 이름은 바꾸지 않았습니다. React Native 프로젝트는 `apply.sh` 에 `react` 와 `react-native` 를 함께 적습니다.
- 남은 과제: 웹 전용 스킬이 아직 없습니다. 웹용 컴포넌트 타입 스킬도 없어, `ts-api` 가 가리키는 `ts-react` 를 웹에서는 받지 못합니다.
- 웹 전용 스킬 16개를 `react-web` 그룹으로 넣었습니다.  
  `react` 그룹은 React Native 프로젝트도 받기 때문에 웹 전용 스킬을 거기에 두지 않았습니다.
- `layer-app-main`, `layer-app-router` 는 같은 이름의 React Native 스킬이 있어 이름 끝에 `-web` 을 붙였습니다.
- 본문은 원본 그대로 두었고, `layer-app-html` 만 예시의 프로젝트 이름과 120자를 넘는 줄을 고쳤습니다.
- 용어집에 `react-web` 을 더하고 `react-dom` 의존성으로 찾게 했습니다.  
  웹도 지원하는 Expo 프로젝트는 `react-dom` 을 함께 가지므로 두 용어가 같이 잡힐 수 있습니다.
- 남은 과제: 웹용 컴포넌트 타입 스킬은 여전히 없습니다.
- 웹 전용 스킬 3개를 더 넣어 `react-web` 그룹이 19개가 됐습니다.  
  더한 것은 `layer-features-hooks-use-state`, `layer-shared-layouts`, `layer-shared-lib` 입니다.
- 웹 스킬 묶음의 안내문을 `skills/react-web/README.md` 에 두었습니다.  
  프로젝트 이름이 든 상태 줄과 「이 저장소의 값」 표는 빼고, 바뀐 스킬 이름 두 개와 검증 명령의 경로를 고쳤습니다.
- 남은 과제: 안내문이 가리키는 `bulletproof-react-ko` 스킬은 이 저장소에 없습니다.

## 2026-12-24

- 웹 프로젝트에서 고친 스킬 15개를 `react-web` 그룹에 다시 받았고, 그중 10개의 본문이 바뀌었습니다.
- 새 스킬 `layer-common` 을 넣어 `react-web` 그룹이 20개가 됐습니다.  
  eslint 규칙 이름에 든 프로젝트 이름은 빼고 넣었습니다.
- 이름 두 개의 `-web`, 앞머리의 `applies-to`, `layer-app-html` 의 예시 이름과 긴 줄은 처음 넣을 때와 같이 고쳤습니다.
- 그룹 안내문은 새로 받지 못해, `layer-common` 한 행과 스킬 수만 이 저장소에서 고쳤습니다.
- 남은 웹 스킬 4개도 다시 받았고, `layer-shared-lib` 의 예시 두 줄에 자료형이 더해진 것만 달랐습니다.

## 2026-12-31

- 웹 스킬의 규칙을 그대로 따르면 얻는 것 없이 파일이 나뉘는 문제를 고쳤습니다.  
  근거와 까닭은 `raw/2026-12-31-react-dashboard-file-splitting.md` 와 `wiki/patterns/split-without-benefit.md` 에 있습니다.
- 조회는 쓰는 곳에서 `useQuery(xxxOptions())` 로 바로 부릅니다.  
  컴포넌트의 hook 은 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기에만 만듭니다.
- 기능 안에서 함께 쓰는 타입은 `types.ts` 하나에 모읍니다.  
  창과 창 안 내용은 컴포넌트 둘로 나누되 같은 파일에 둡니다.
- `agentic-coding` 과 `code-reviewer` 에 새로 만드는 코드의 이유를 묻는 규칙을 더했습니다.
- 스킬끼리 다르던 콜백 자료형, `null`, import 나누기 규칙을 맞췄습니다.
- 남은 과제: 비교에 쓴 대표 작업이 2개뿐입니다.  
  `prompts/gate.md` 가 권하는 10개에 못 미칩니다.
