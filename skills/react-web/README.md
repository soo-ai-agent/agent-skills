# 화면 계층 스킬 템플릿

> 대상: Bulletproof React 구조(`공용 코드 -> features -> app`)를 따르는 React 단일 페이지 앱(SPA)

브라우저가 `index.html` 을 받은 뒤 기능 화면 하나가 그려지기까지를   
Bulletproof React 의 세 모듈(app, features, 공용 코드)에 나눠 담은 에이전트 스킬 템플릿이다.  
모듈 안에서 맡는 파일 묶음 하나가 스킬 하나다.  
hook 은 React 와 라이브러리 hook 마다, 컴포넌트는 종류(버튼, 창)마다 스킬을 하나씩 더 두고, 모든 계층에 공통인 규칙은 `layer-common` 하나에 두어서 스킬은 20개다.  
스킬마다 맡는 파일과 그 예시 코드, 맡는 일, 모르는 것, 위아래와 잇는 자리, 판단 기준, 작업 순서, 적발 신호를 적었다.

코드를 어느 모듈에 둘지는 이 템플릿이 정하지 않는다.  
그 판단은 Bulletproof React 구조 스킬(`bulletproof-react-ko`)의 「어디에 둘지 정하는 순서」가 맡고,   
이 템플릿은 그 결과 각 모듈에 온 코드를 어떻게 쓰는지만 정한다.

## 들어 있는 파일

각 스킬은 `<스킬>/SKILL.md` 에 있다. 이 `README.md` 는 스킬이 아니다.

### 공통: 모든 계층에 똑같이 적용한다

| 스킬                                  | 맡는 파일                    | 다루는 것                                           |
|---------------------------------------|------------------------------|-----------------------------------------------------|
| [layer-common](layer-common/SKILL.md) | `src/` 의 모든 `.ts`, `.tsx` | 매개변수와 import 줄바꿈, 자료형 명시, 값 옮겨 담기 |

### app: 앱을 띄우고 주소와 화면을 잇는다

| 스킬                                                  | 맡는 파일                   | 다루는 것                                     |
|-------------------------------------------------------|-----------------------------|-----------------------------------------------|
| [layer-app-html](layer-app-html/SKILL.md)             | `index.html`                | 꼭 있는 항목, HTML 에서만 되는 일             |
| [layer-app-main-web](layer-app-main-web/SKILL.md)     | 앱 진입 파일, 전역 Provider | 앱을 띄우는 순서                              |
| [layer-app-router-web](layer-app-router-web/SKILL.md) | 라우터                      | route 배열, 로그인 확인, 오류 경계, 지연 로딩 |
| [layer-app-pages](layer-app-pages/SKILL.md)           | 라우트 화면                 | 주소 하나에 파일 하나, feature 조립           |

### features 컴포넌트: 화면을 그린다

| 스킬                                                                          | 맡는 파일 | 다루는 것                                                                    |
|-------------------------------------------------------------------------------|-----------|------------------------------------------------------------------------------|
| [layer-features-components](layer-features-components/SKILL.md)               | 컴포넌트  | 조회 하나 그리기, hook 으로 빼는 기준, 불러오는 중과 실패, 목록, 기능 테스트 |
| [layer-features-components-button](layer-features-components-button/SKILL.md) | 버튼      | `onClick` 에 넘기는 함수, 태그와 이름                                        |
| [layer-features-components-dialog](layer-features-components-dialog/SKILL.md) | 창        | 창과 창 안 내용을 한 파일에 두기                                             |

### features hook: 컴포넌트가 그릴 값을 만든다

| 스킬                                                                            | 맡는 파일                | 다루는 것                       |
|---------------------------------------------------------------------------------|--------------------------|---------------------------------|
| [layer-features-hooks](layer-features-hooks/SKILL.md)                           | hook                     | 만드는 때, 이름, 돌려주는 값    |
| [layer-features-hooks-use-query](layer-features-hooks-use-query/SKILL.md)       | `useQuery`               | 조회를 부르는 자리와 상태 셋    |
| [layer-features-hooks-use-mutation](layer-features-hooks-use-mutation/SKILL.md) | `useMutation`            | 변경 부르기, 다시 받기와 알림   |
| [layer-features-hooks-use-state](layer-features-hooks-use-state/SKILL.md)       | `useState`               | 상태를 최소로, 상태를 두는 자리 |
| [layer-features-hooks-use-ref](layer-features-hooks-use-ref/SKILL.md)           | `useRef`                 | 그리는 데 쓰지 않는 값          |
| [layer-features-hooks-use-effect](layer-features-hooks-use-effect/SKILL.md)     | `useEffect`              | React 밖과 맞추기, 의존성 배열  |
| [layer-features-hooks-use-memo](layer-features-hooks-use-memo/SKILL.md)         | `useMemo`, `useCallback` | 성능 최적화로만                 |
| [layer-features-hooks-use-context](layer-features-hooks-use-context/SKILL.md)   | `useContext`             | Context 를 만들 때              |
| [layer-features-hooks-use-reducer](layer-features-hooks-use-reducer/SKILL.md)   | `useReducer`             | 상태를 바꾸는 규칙 모으기       |

### features 요청: 서버와 주고받는다

| 스킬                                              | 맡는 파일                                | 다루는 것        |
|---------------------------------------------------|------------------------------------------|------------------|
| [layer-features-api](layer-features-api/SKILL.md) | 기능 폴더의 `api/`, `types.ts`, `utils/` | 요청, 타입, 계산 |

### 공용 코드: 앱 전체가 함께 쓴다

| 스킬                                                  | 맡는 파일         | 다루는 것                                           |
|-------------------------------------------------------|-------------------|-----------------------------------------------------|
| [layer-shared-lib](layer-shared-lib/SKILL.md)         | `src/lib/`        | HTTP 창구, 서버 캐시 client, 로그인 확인, 설정 상수 |
| [layer-shared-layouts](layer-shared-layouts/SKILL.md) | 레이아웃 컴포넌트 | 앱 셸, 오류 화면, 화면 틀                           |

폴더 하나가 스킬 하나이고, 스킬 이름은 폴더 이름과 같다.  
이름 앞의 `layer-` 는 어느 프로젝트에서나 같은 이름으로 쓰고, 다른 스킬과 이름이 겹치지 않게 붙였다.  
에이전트는 작업이 건드리는 파일의 스킬만 읽는다.

같은 모듈의 스킬은 그 모듈의 공통 규칙(import 방향, 라이브러리 규칙)을 똑같이 담고 있다.  
공통 규칙을 고치면 같은 모듈의 스킬을 모두 함께 고친다.  
features 의 세 스킬은 「feature 폴더」 절을, shared 의 두 스킬은 「공용으로 내리는 기준」 절과 「작업 순서」를 함께 담는다.

## 출처 적기

공식 문서를 따른 문장에는 출처 링크를 단다.  
모양은 `layer-app-main-web` 을 따른다.

- 출처는 외부 공식 문서의 링크만 단다. 근거 설명이나 출처 표는 두지 않는다.
- 출처는 그 문장을 목록 항목으로 쓰고, 바로 아래 하위 항목 `- 출처: 링크` 로 둔다.   
  화면에서도 따로 한 줄로 보인다.   
  목록 여러 줄에 걸친 출처와 예시 코드의 출처는 바로 아래나 위에 `출처: 링크` 문단 하나로 둔다.
- 링크 주소는 파일 끝에 `[이름]: 주소` 로 모은다. 쓰지 않는 링크 정의는 남기지 않는다.
- 스킬이 쓰는 도구(라이브러리, CLI)가 있으면, 그 도구의 공식 문서에서 스킬에 필요한 내용을 골라 그 스킬의 `references/` 에 정리해 둔다.   
  처음 보는 사람도 공식 문서를 열지 않고 이해할 수 있게 쉬운 말로 짧게 쓰고, 출처(문서 링크, 확인한 버전)를 함께 적는다.
- 저장소의 라이브러리 버전이 바뀌면 출처 문서를 그 버전으로 다시 확인하고, 「출처」 절의 버전 줄을 고친다.

## 예시 코드

예시 코드는 따로 절을 두지 않고 「맡는 파일」 절의 파일마다 설명 바로 아래에 둔다.  
목록, 상세, 작성 창이 있는 가상의 게시글 기능으로 그 파일의 코드를 보여 주고, `피할 형태` 는 같은 파일의 예시 뒤에 붙였다.  
코드 블록 하나에 `피할 형태` 하나만 둔다.  
예시의 파일 경로는 Bulletproof React 예제 앱의 모양(`src/app/routes/`, `src/features/<기능>/api/`, `src/lib/`)을 따랐다.  
경로, 이름, 라이브러리(React Router, TanStack Query, Radix Dialog, axios)는 설명용이다.

라이브러리를 부르는 코드는 바로 위 `출처:` 줄의 공식 문서 예제 모양을 따랐다.  
아래 버전에서 타입 검사를 통과했다.  
대상 저장소의 버전이 다르면 그 버전의 문서와 다시 맞춘다.

- react 19, react-router 7(`react-router`, `react-router/dom` 에서 import), @tanstack/react-query 5
- radix-ui(`import { Dialog } from "radix-ui"`), axios 1, react-i18next

## 검증

템플릿을 고친 뒤 저장소 루트에서 실행한다.  
모든 명령은 아무것도 출력하지 않아야 한다.

```bash
T=skills/react-web
find $T -name '*.md' -print0 | while IFS= read -r -d '' doc_file; do
  perl -CSD -Mutf8 -ne \
    'chomp; print "$ARGV:$.: ", length($_), "\n" if length($_) > 120 && !/^\s*\|/' "$doc_file"
done
grep -rnP '[\x{00B7}\x{2013}\x{2014}\x{2018}\x{2019}\x{201C}\x{201D}\x{2190}-\x{21FF}]' $T
# 상대 링크가 모두 실제 파일을 가리키는지
for doc_file in $(find $T -name '*.md' ! -name README.md); do
  grep -oE '\]\([^)#h][^)]*\)' "$doc_file" | sed -E 's/\]\((.*)\)/\1/' | while read -r link; do
    [ -e "$(dirname "$doc_file")/$link" ] || echo "$doc_file -> $link"
  done
done
# 채우지 않은 자리표시가 남지 않았는지
grep -rn '{{' $T --include=SKILL.md
git diff --check
```
