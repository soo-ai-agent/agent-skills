# layer-domain-hooks-use-effect 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-effect`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: effect 를 쓰는 때, 정리 함수, 화면이 보이는 동안만 도는 효과, 의존성 배열을 정합니다.
- 맡지 않는 일: ref 의 규칙은 `layer-domain-hooks-use-ref` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 브라우저 API 와 외부 위젯을 위치 구독, 앱 상태, 뒤로 가기, WebView 로 바꿨습니다.
- `useFocusEffect` 절을 더했습니다.
- `useSyncExternalStore` 권고는 옮겨 온 프로젝트가 쓰지 않아 뺐습니다.
- 최신 콜백을 ref 에 두는 모양을 더했습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-effect` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- effect 는 React 밖과 맞출 때 쓴다는 점: `reactjs/react.dev` 의 `reference/react/useEffect.md`
- 빈 의존성의 뜻: `reactjs/react.dev` 의 `learn/lifecycle-of-reactive-effects.md`
- 객체와 함수 의존성: `reactjs/react.dev` 의 `learn/removing-effect-dependencies.md`
- `useFocusEffect` 와 `useCallback`, 정리 함수가 불리는 때: `react-navigation.github.io` 의 `version-7.x/use-focus-effect.md`
- 가려진 화면이 붙은 채로 남는다는 점: `react-navigation.github.io` 의 `version-7.x/navigation-lifecycle.md`
- `AppState`, `BackHandler` 의 구독과 해제: `facebook/react-native-website` 의 `docs/appstate.md`, `docs/backhandler.md`
- 옮겨 온 프로젝트에는 effect 안에서 `useRef` 표시로 한 번만 실행하는 훅이 있어, 적발 신호에 해당할 수 있습니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
