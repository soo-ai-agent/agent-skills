# layer-app-router 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 라우터 규칙 스킬(`layer-app-router`)을 React Native(React Navigation)의 화면 스택에 맞게 다시 썼습니다.
- 맡는 일: 화면 스택 파일과 param list 타입에 둘 것과 두지 않을 것, 화면이 스택을 쓰는 모양을 정합니다.
- 맡지 않는 일: 본 화면에 들어가기 전 단계의 스택과 `NavigationContainer` 는 맡지 않습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

웹 스킬의 규칙은 React Router 의 route 배열에 기대고 있어, 구성만 남기고 내용은 화면 스택에 맞게 새로 썼습니다.

| 웹 스킬의 내용                          | 이 스킬                                              |
|-----------------------------------------|------------------------------------------------------|
| `createBrowserRouter` 의 route 배열     | `Stack.Navigator` 안의 `Stack.Screen` 목록           |
| 주소(path)와 주소 매개변수              | 화면 이름과 param list 타입의 params                 |
| 로그인 확인은 앱 셸 route 의 `loader`   | 들어가기 전 조건은 화면 스택 바깥의 진입 단계가 맡음 |
| 앱 셸 밖의 형제 route                   | 진입 단계가 따로 갖는 스택                           |
| 하위 화면은 메뉴 route 의 `children`    | 본 화면은 스택 하나에 나란히 등록                    |
| 빈 주소(`/`)의 `redirect`               | 맨 위에 등록한 화면이 처음 화면                      |
| route 단위 지연 로딩                    | 화면을 직접 import 해 `component` 로 걺              |
| 화면에 props 를 넘기지 않음             | 그대로. 화면은 `route.params` 를 읽음                |
| `createMemoryRouter` 로 테스트          | 실제 `NavigationContainer` 와 스택을 띄워 테스트     |
| 오류 경계, 앱 셸, `handle` 의 메뉴 이름 | 뺌                                                   |
| `useMatches` 의 끝 `/`                  | 뺌                                                   |
| 라이브러리는 공식 문서 모양으로 쓴다    | 뺌. `layer-app-main` 에 있음                         |

- 오류 경계는 React Navigation 7 문서에서 화면마다 정하는 방법을 찾지 못해 뺐습니다.
- 앱 셸과 메뉴 이름은 헤더와 사이드바를 스택이 그리지 않는 구성이라 뺐습니다.
- 새로 더한 것은 param list 타입, 화면과 훅이 스택을 쓰는 타입, 이동 함수를 고르는 기준입니다.

## 공식 문서 확인

2026-12-13 에 React Navigation 7 기준으로 확인했습니다.  
문서 사이트 대신 `react-navigation/react-navigation.github.io` 저장소의 `versioned_docs/version-7.x` 파일을 읽었습니다.

| 스킬의 내용                                                     | 확인한 원본                 |
|-----------------------------------------------------------------|-----------------------------|
| `component` 에 inline 함수를 넘기면 화면이 떼어졌다 붙음        | `hello-react-navigation.md` |
| render callback 은 최적화가 빠짐, `getComponent` 로 늦게 불러옴 | `screen.md`                 |
| 조건에 따라 화면을 등록하면 `navigate` 없이 넘어감              | `auth-flow.md`              |
| 먼저 정의한 화면이 먼저 보임                                    | `auth-flow.md`              |
| 내비게이터를 되도록 겹치지 않음                                 | `nesting-navigators.md`     |
| param list 는 `type` 이어야 하고 params 가 없으면 `undefined`   | `typescript.md`             |
| `NativeStackScreenProps`, `useNavigation` 타입은 검사되지 않음  | `typescript.md`             |
| params 는 JSON 으로 옮길 수 있는 값을 권함                      | `params.md`                 |
| 함수와 클래스 인스턴스를 params 에 넣으면 경고                  | `troubleshooting.md`        |
| `navigate` 의 `merge`, `pop` 옵션과 `reset`                     | `navigation-object.md`      |
| `navigate` 와 `push` 의 차이, `goBack`                          | `navigating.md`             |
| `replace`                                                       | `stack-actions.md`          |
| React Navigation 을 mock 하지 않고 실제 내비게이터로 테스트     | `testing.md`                |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- 링크의 `#best-practices-when-nesting` 은 원본의 제목에서 추정한 주소입니다.
- 문서는 이전 화면에 결과를 돌려줄 때 `popTo` 를 예시로 듭니다.
- 이 스킬은 같은 일을 하는 `navigate` 의 `merge`, `pop` 옵션을 적었습니다.
- 문서는 params 에 식별자 같은 최소한의 값만 넣고 데이터 객체는 넣지 말라고 권합니다.
- 이 권고는 옮겨 온 프로젝트의 코드가 객체를 params 로 넘기고 있어 규칙으로 넣지 않았습니다.
- "화면 이름을 담는 상수를 만들지 않는다"와 "스택은 훅도 props 도 갖지 않는다"는 문서가 아니라 이 스킬이 정한 관례입니다.
