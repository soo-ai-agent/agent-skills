# layer-domain-hooks-use-ref 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-features-hooks-use-ref`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: 그리는 데 쓰지 않는 값을 ref 에 두는 법과 읽고 쓰는 자리를 정합니다.
- 맡지 않는 일: effect 의 규칙은 `layer-domain-hooks-use-effect` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- ref 에 두는 값의 종류를 옮겨 온 프로젝트의 쓰임(진행 중 표시, 최신 콜백, 취소 도구)으로 적었습니다.
- DOM 요소를 명령을 보낼 뷰(WebView)로 바꿨습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-hooks-use-ref` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 렌더 중에 읽거나 쓰지 않는다는 점: `reactjs/react.dev` 의 `reference/react/useRef.md`
- ref 를 쓰는 때: `reactjs/react.dev` 의 `learn/referencing-values-with-refs.md`
- 이름을 `Ref` 로 끝내는 것과 `try`, `finally` 로 감싸는 것은 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
