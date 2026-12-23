# layer-app-router-web 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 프로젝트(Vite, React Router, TanStack Query)에서 쓰던 스킬을 옮겼습니다.
- 맡는 일: 라우터 파일의 route 배열, 로그인 확인, 오류 경계, 지연 로딩을 정합니다.
- 맡지 않는 일: React Native 앱은 짝이 되는 `layer-app-router` 스킬이 맡습니다.
- 모델 한정 주의: 없음

## 옮기며 바꾼 것

- 이름을 `layer-app-router` 에서 `layer-app-router-web` 으로 바꿨는데, 같은 이름의 React Native 스킬이 있기 때문입니다.
- 앞머리에 `applies-to: [react-web]` 한 줄을 더했습니다.

## 공식 문서 확인

- 스킬의 규칙과 출처 링크는 원본을 쓴 쪽이 확인한 것이고, 이 저장소로 옮기면서 다시 확인하지 않았습니다.
