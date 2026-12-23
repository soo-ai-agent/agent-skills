# layer-domain-hooks-use-memo 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-memo`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: `useMemo`, `useCallback` 을 쓰는 경우와 쓰지 않는 경우를 정합니다.
- 맡지 않는 일: `memo` 로 컴포넌트를 감싸는 일은 `layer-domain-components` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- `useFocusEffect` 에 넘길 함수를 쓰는 경우에 더했습니다.
- Context `value` 를 묶는 항목은 `layer-domain-hooks-use-context` 로 옮겼습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-memo` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 쓰는 경우: `reactjs/react.dev` 의 `reference/react/useMemo.md`, `reference/react/useCallback.md`
- `useFocusEffect` 의 함수는 `useCallback` 으로 감싼다는 점: `react-navigation.github.io` 의 `version-7.x/use-focus-effect.md`
- React 문서는 React Compiler 가 메모이제이션을 대신할 수 있다고 안내합니다.
- 옮겨 온 프로젝트는 React Compiler 를 쓰지 않아 그 내용은 넣지 않았습니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
