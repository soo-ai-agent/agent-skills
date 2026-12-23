# layer-domain-hooks 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 도메인의 훅을 만드는 때, 이름, 돌려주는 값, 훅끼리 잇는 법, 훅 테스트를 정합니다.
- 맡지 않는 일: React 훅마다의 규칙은 `layer-domain-hooks-use-*` 스킬이 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 조회를 `use-get-<자원>` 과 컴포넌트의 hook 두 단으로 나누는 규칙을 뺐습니다.
- 컴포넌트마다 hook 하나를 두는 규칙을, 훅 하나에 역할 하나와 화면이 훅을 잇는 규칙으로 바꿨습니다.
- 훅이 다른 훅을 부르던 예시를, 화면이 결과를 인자로 넘기는 모양으로 바꿨습니다.
- 주소에 두는 검색어(`useSearchParams`) 절을 뺐습니다.
- 훅 위의 JSDoc 과 `export interface` 반환 타입을 더했습니다.
- `useLayoutEffect`, `useSyncExternalStore`, `useId`, `useTransition`, `useDeferredValue` 표는 옮겨 온 프로젝트가 쓰지 않아 뺐습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 훅 이름과 `use` 접두사, 상태 로직만 나눈다는 점: `reactjs/react.dev` 의 `learn/reusing-logic-with-custom-hooks.md`
- 훅을 부르는 자리: `reactjs/react.dev` 의 `reference/rules/rules-of-hooks.md`
- "훅이 다른 커스텀 훅을 부르지 않는다"는 React 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- React 문서는 커스텀 훅이 다른 훅을 부르는 것을 막지 않습니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
