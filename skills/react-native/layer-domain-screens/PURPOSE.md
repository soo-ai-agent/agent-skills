# layer-domain-screens 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 라우트 화면 규칙 스킬(`layer-app-pages`)을 React Native 의 화면에 맞게 다시 썼습니다.
- 맡는 일: 도메인의 화면 파일과 그 옆 스타일 파일에 둘 것과 두지 않을 것을 정합니다.
- 맡지 않는 일: 화면 등록과 이동 함수는 `layer-app-router` 가, 컴포넌트와 훅의 타입은 `ts-react` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                                | 이 스킬                                              |
|-----------------------------------------------|------------------------------------------------------|
| 화면은 `src/app/routes` 에 있음               | 화면은 도메인의 `screens` 폴더에 있음                |
| 주소 매개변수를 `useParams` 로 읽음           | `route.params` 를 화면이 props 로 받아 읽음          |
| feature 컴포넌트가 자기 데이터를 직접 받음    | 화면이 훅을 불러 받은 값을 컴포넌트에 props 로 넘김  |
| feature 끼리 import 하지 않음                 | 훅끼리 부르지 않고, 다른 도메인은 화면이 가져와 이음 |
| `PageContainer` 로 화면 틀을 감쌈             | 화면이 안전 영역을 `SafeAreaView` 와 `edges` 로 정함 |
| 스타일은 CSS 모듈과 `data-*` 속성             | 스타일은 `.styles.ts` 와 `getXStyle(값)`             |
| `createMemoryRouter` 로 화면 테스트           | 실제 스택에 화면을 등록해 params 를 넘김             |
| 오류 경계, `<main>`, 사이드바 메뉴, 지연 로딩 | 뺌                                                   |
| 라이브러리는 공식 문서 모양으로 쓴다          | 뺌. `layer-app-main` 에 있음                         |

- 가장 크게 바뀐 것은 데이터의 방향입니다.
- 웹 스킬은 컴포넌트가 데이터를 직접 받게 하지만, 옮겨 온 프로젝트는 화면이 훅을 부르고 컴포넌트는 props 를 받습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-app-pages` 입니다.
- 오류 경계는 옮겨 온 프로젝트에 없어 뺐습니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                  | 확인한 원본                                                            |
|----------------------------------------------|------------------------------------------------------------------------|
| 화면은 `route` 를 props 로 받음              | `react-navigation.github.io` 의 `version-7.x/route-object.md`          |
| `NativeStackScreenProps`                     | `react-navigation.github.io` 의 `version-7.x/typescript.md`            |
| 컴포넌트는 순수해야 함                       | `reactjs/react.dev` 의 `learn/keeping-components-pure.md`              |
| `key` 로 상태 초기화                         | `reactjs/react.dev` 의 `learn/preserving-and-resetting-state.md`       |
| `SafeAreaView` 의 `edges`                    | `react-native-safe-area-context` 의 `docs/docs/api/safe-area-view.mdx` |
| React Native 의 `SafeAreaView` 는 deprecated | `facebook/react-native-website` 의 `docs/safeareaview.md`              |
| 스타일을 렌더 함수 밖으로 옮기면 읽기 쉬움   | `facebook/react-native-website` 의 `docs/stylesheet.md`                |
| 스타일 배열은 뒤의 것이 앞의 것을 덮음       | `facebook/react-native-website` 의 `docs/style.md`                     |
| `activeOpacity`                              | `facebook/react-native-website` 의 `docs/touchableopacity.md`          |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- React Navigation 문서는 `SafeAreaView` 와 `useSafeAreaInsets` 를 함께 쓰면 깜빡일 수 있다며 `useSafeAreaInsets` 를 권합니다.
- 이 권고는 옮겨 온 프로젝트의 화면이 둘을 함께 쓰고 있어 규칙으로 넣지 않았습니다.
- "화면은 `useState`, `useEffect` 를 쓰지 않는다", "훅끼리 부르지 않는다", "`style` 에 객체를 적지 않는다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- 아직 나오지 않은 다음 버전의 React Native 문서는 `TouchableOpacity` 를 deprecated 로 적고 `Pressable` 을 쓰라고 합니다.
- React Native 0.81 문서에는 그 표시가 없어 `activeOpacity` 규칙을 그대로 두었고, 버전을 올릴 때 다시 정해야 합니다.
