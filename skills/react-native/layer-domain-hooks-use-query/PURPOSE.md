# layer-domain-hooks-use-query 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-query`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 조회 훅이 `useQuery` 결과를 그릴 값과 상태로 바꿔 돌려주는 법을 정합니다.
- 맡지 않는 일: 요청 함수와 DTO 변환은 `layer-domain-api` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- `use-get-<자원>` 과 컴포넌트의 hook 두 단을, 조회 하나에 훅 하나로 바꿨습니다.
- `status` 문자열 셋으로 나누는 규칙을, `services` 가 정한 상태 enum 으로 바꿨습니다.
- queryKey 를 요청 파일의 조회 옵션이 아니라 조회 훅에 적는 것으로 바꿨습니다.
- `signal` 넘기기와 `skipToken` 을 더했습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-query` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 조회 상태와 `data`: `TanStack/query` 의 `guides/queries.md`
- queryKey 에 담을 값: `TanStack/query` 의 `guides/query-keys.md`
- `signal` 과 취소: `TanStack/query` 의 `guides/query-cancellation.md`
- `enabled` 와 `skipToken`: `TanStack/query` 의 `guides/disabling-queries.md`
- 함께 보내는 조회와 기다리는 조회: `TanStack/query` 의 `guides/parallel-queries.md`, `guides/dependent-queries.md`
- `useQuery` 의 콜백이 없어졌다는 점: `TanStack/query` 의 `guides/migrating-to-v5.md`
- 옮겨 온 프로젝트는 조회 훅 넷이 저마다 다른 조회를 써서, 같은 조회를 나누는 규칙은 적지 않았습니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
