# layer-domain-hooks-use-mutation 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-mutation`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 서버 데이터나 기기 저장을 바꾸는 훅의 모양과, `useMutation` 을 들일 때 지킬 것을 정합니다.
- 맡지 않는 일: 버튼은 `layer-domain-components-button` 이, 진행 중 표시는 `layer-domain-hooks-use-ref` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 옮겨 온 프로젝트는 `useMutation` 을 쓰지 않습니다.
- 그래서 지금 쓰는 모양(훅의 async 함수, 진행 중 표시, 콜백 인자)을 앞에 적었습니다.
- `useMutation` 의 규칙은 들일 때 지킬 것으로 줄여 남겼고, 실제 코드로 확인한 것이 아닙니다.
- 토스트를 알림 도구로 바꿨습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-mutation` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- `mutate()` 에 넘긴 콜백은 컴포넌트가 붙어 있을 때만 불린다는 점, `mutateAsync`: `TanStack/query` 의 `guides/mutations.md`
- 변경 뒤 무효화: `TanStack/query` 의 `guides/invalidations-from-mutations.md`
- "진행 중에 다시 부른 것을 버린다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
