# layer-domain-hooks-use-context 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-context`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: Context 를 만들기 전에 볼 것과 만들 때 지킬 것을 정합니다.
- 맡지 않는 일: 전역 Provider 를 두는 자리는 `layer-app-main` 이 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 옮겨 온 프로젝트는 Context 를 만들어 쓰지 않습니다.
- 그래서 이 스킬의 규칙은 React 문서로 적은 것이고, 실제 코드로 확인한 것이 아닙니다.
- Provider 밖에서 읽으면 오류를 던지는 규칙을, `null` 을 쓰지 않는 관례에 맞춰 기본값의 변경 함수가 오류를 내는 것으로 바꿨습니다.
- "만들기 전에 사용자에게 알린다"를 더했습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-context` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 값이 바뀌면 읽는 컴포넌트가 다시 렌더된다는 점, `useMemo` 로 묶기: `reactjs/react.dev` 의 `reference/react/useContext.md`
- Context 를 쓰기 전에 볼 것: `reactjs/react.dev` 의 `learn/passing-data-deeply-with-context.md`
- 상태와 변경 함수의 Context 나누기: `reactjs/react.dev` 의 `learn/scaling-up-with-reducer-and-context.md`
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
