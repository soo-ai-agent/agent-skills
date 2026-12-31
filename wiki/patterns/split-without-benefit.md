# 얻는 것 없이 파일을 나눈다

- 종류: 실패 모드
- 관련 스킬: `layer-features-hooks`, `layer-features-hooks-use-query`, `layer-features-components`,
  `layer-features-components-dialog`, `layer-features-api`, `agentic-coding`, `code-reviewer`

## 현상

스킬이 "늘 이렇게 나눈다"고만 적고 조건과 까닭을 적지 않으면, 에이전트는 나눠서 좋아지는 것이 없는 곳에도 파일을 만듭니다.  
끝내기 전 검사와 적발 신호가 같은 모양을 요구하면, 검사를 통과하려고 더 많이 만듭니다.

- 다른 함수의 결과를 그대로 돌려주는 hook
- 타입 하나만 담은 파일
- 버튼 하나를 창에 넘기기만 하는 컴포넌트

## 근거

- `raw/2026-12-31-react-dashboard-file-splitting.md`

## 대응

- 새로 만들라는 규칙에는 만드는 조건과 좋아지는 것을 함께 적습니다.
- 만들지 않는 때와 피할 형태도 적습니다.
- 규칙을 고치면 검사 명령, 적발 신호, 판단 기준 표, 예시를 함께 고칩니다.  
  하나라도 옛 모양이면 에이전트가 그쪽을 따릅니다.
- "이득이 없다"를 핑계로 실패 표시나 접근성 규칙까지 빼지 않도록, 빼지 않을 것을 함께 적습니다.
