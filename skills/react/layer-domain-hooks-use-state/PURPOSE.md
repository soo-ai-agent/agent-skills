# layer-domain-hooks-use-state 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-state`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 무엇을 상태로 두고 어디에 두는지, 처음 값과 다음 값을 만드는 법을 정합니다.
- 맡지 않는 일: 상태의 타입을 적는 법은 `ts-react` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 상태를 두는 첫 자리를 컴포넌트 안에서 훅으로 바꿨습니다.
- 주소에 두는 값(`useSearchParams`)을 화면 params 와 기기 저장으로 바꿨습니다.
- "없음"을 `null` 이 아니라 상태 enum 으로 나타내는 규칙을 더했습니다.
- 개인 블로그 링크를 빼고 React 문서로 바꿨습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-state` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 처음 값을 만드는 함수와 갱신 함수: `reactjs/react.dev` 의 `reference/react/useState.md`
- 계산되는 값과 중복 상태, `initial` 로 시작하는 이름: `reactjs/react.dev` 의 `learn/choosing-the-state-structure.md`
- 가장 가까운 공통 부모로 올리기: `reactjs/react.dev` 의 `learn/sharing-state-between-components.md`
- "상태는 훅이 갖는다"와 "`null` 을 쓰지 않는다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
