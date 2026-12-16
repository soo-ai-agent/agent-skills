# layer-domain-hooks-use-reducer 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-reducer`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 여러 사건이 한 상태를 바꿀 때 다음 상태를 만드는 규칙을 두는 자리를 정합니다.
- 맡지 않는 일: 상태의 일반 규칙은 `layer-domain-hooks-use-state` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 옮겨 온 프로젝트는 `useReducer` 를 쓰지 않습니다.
- 그래서 지금 쓰는 모양(다음 상태를 만드는 순수 함수와 갱신 함수)을 앞에 적었습니다.
- `useReducer` 의 규칙은 들일 때 지킬 것으로 남겼고, 실제 코드로 확인한 것이 아닙니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-reducer` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 리듀서는 순수해야 한다는 점: `reactjs/react.dev` 의 `reference/react/useReducer.md`
- 쓰는 때와 `useState` 와 섞어 써도 된다는 점: `reactjs/react.dev` 의 `learn/extracting-state-logic-into-a-reducer.md`
- 갱신 함수는 순수해야 한다는 점: `reactjs/react.dev` 의 `reference/react/useState.md`
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
