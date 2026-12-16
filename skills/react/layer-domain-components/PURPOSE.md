# layer-domain-components 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 기능 컴포넌트 규칙 스킬(`layer-features-components`)을 React Native 앱의 컴포넌트에 맞게 다시 썼습니다.
- 맡는 일: 도메인의 컴포넌트와 그 옆 스타일 파일에 둘 것, 상태별로 그리기, 목록, 접근성, 컴포넌트 테스트를 정합니다.
- 맡지 않는 일: 화면은 `layer-domain-screens` 가, 요청과 판단은 `layer-domain-api` 가, props 의 타입은 `ts-react` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                                  | 이 스킬                                                 |
|-------------------------------------------------|---------------------------------------------------------|
| 컴포넌트가 자기 hook 으로 데이터를 직접 받음    | 화면이 훅을 불러 받은 값을 props 로 넘김                |
| 열림, 펼침 상태는 컴포넌트 안 `useState`        | 컴포넌트는 상태를 갖지 않고 `visible` 을 props 로 받음  |
| hook 은 조회, 변경, 이동이 있는 컴포넌트에 둠   | 훅은 컴포넌트가 스스로 해야 하는 일에만 부름            |
| hook 이 준 `status` 문자열로 그릴 것을 고름     | props 로 받은 상태 enum 을 `switch` 와 `never` 로 가름  |
| 화면의 문장은 번역 키                           | 화면의 문장은 `enums` 의 문구                           |
| 태그의 뜻, `<label>`, 제목 단계                 | `accessibilityRole`, `accessibilityLabel`, `Modal` 닫기 |
| `{count && <A />}` 는 삼항으로 `null`           | 양쪽이 태그인 삼항과 `<></>`                            |
| CSS 모듈과 `data-*` 속성                        | `.styles.ts`, 스타일 표, `getXStyle(값)`                |
| Testing Library 와 HTTP 창구 mock               | `react-test-renderer` 와 접근성 속성으로 찾기           |
| `memo` 의 비교 규칙 표                          | 재기 전에는 더하지 않는다는 규칙만 남김                 |
| `querySelector`, ref, `<main>`, `StrictMode` 절 | 뺌                                                      |
| 라이브러리는 공식 문서 모양으로 쓴다            | 뺌. `layer-app-main` 에 있음                            |

- 가장 크게 바뀐 것은 데이터의 방향과 상태의 자리입니다.
- 옮겨 온 프로젝트의 컴포넌트에는 `useState`, `useEffect`, `memo`, `useMemo`, `useCallback` 이 하나도 없습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-components` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                       | 확인한 원본                                                |
|---------------------------------------------------|------------------------------------------------------------|
| 컴포넌트 정의를 다른 컴포넌트 안에 두지 않음      | `reactjs/react.dev` 의 `learn/your-first-component.md`     |
| `&&` 왼쪽의 숫자 `0` 이 그대로 그려짐             | `reactjs/react.dev` 의 `learn/conditional-rendering.md`    |
| `key` 는 데이터의 값으로, index 는 버그를 부름    | `reactjs/react.dev` 의 `learn/rendering-lists.md`          |
| 렌더는 순수해야 함                                | `reactjs/react.dev` 의 `learn/keeping-components-pure.md`  |
| `memo` 는 성능을 위해서만, Profiler 로 확인       | `reactjs/react.dev` 의 `reference/react/memo.md`           |
| 글자는 `Text` 안에                                | `facebook/react-native-website` 의 `docs/text.md`          |
| `ScrollView` 는 한 번에 그리고 `FlatList` 는 늦게 | `facebook/react-native-website` 의 `docs/scrollview.md`    |
| 접근성 속성의 뜻                                  | `facebook/react-native-website` 의 `docs/accessibility.md` |
| `Modal` 의 `onRequestClose`                       | `facebook/react-native-website` 의 `docs/modal.md`         |
| `StyleSheet`, `activeOpacity`                     | `facebook/react-native-website` 의 `docs/stylesheet.md` 등 |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- React 문서는 `react-test-renderer` 를 더는 관리하지 않는다고 밝히고 React Native Testing Library 로 옮기기를 권합니다.
- 이 권고는 옮겨 온 프로젝트의 테스트가 `react-test-renderer` 를 쓰고 있어 규칙으로 넣지 않았습니다.
- React 문서는 `&&` 왼쪽을 boolean 으로 만들면 된다고 하지만, 옮겨 온 프로젝트는 삼항만 쓰므로 그 규칙을 따랐습니다.
- "컴포넌트는 상태를 갖지 않는다", "문구는 `enums` 에 둔다", "`style` 에 객체를 적지 않는다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- 아직 나오지 않은 다음 버전의 React Native 문서는 `TouchableOpacity` 를 deprecated 로 적고 `Pressable` 을 쓰라고 합니다.
- React Native 0.81 문서에는 그 표시가 없어 `activeOpacity` 규칙을 그대로 두었고, 버전을 올릴 때 다시 정해야 합니다.
