# 커뮤니티 토론: 명예의 전당

출처: https://frontend-fundamentals.com/code-quality/code/community/good-discussions.html (토스, MIT)
토론 원문: https://github.com/toss/frontend-fundamentals/discussions

문서의 4가지 기준으로 바로 판정되지 않는 "A vs B" 질문이 들어왔을 때 참고한다. 결론이 아니라 **논점**을 가져다 쓴다. 팀 컨벤션 문제는 어느 쪽이든 일관되게 쓰는 것이 답인 경우가 많다.

## 조건부 렌더링: `&&`/삼항 vs `<If />` 선언적 컴포넌트 ([#4](https://github.com/toss/frontend-fundamentals/discussions/4))

- 논리 연산자 vs 선언적 컴포넌트: 직관적인 코드 vs 일관된 패턴 유지
- TypeScript 타입 안전성: `<If />` 컴포넌트가 타입 좁히기를 방해할 수 있다
- 렌더링 성능: `<If />`가 short-circuit을 보장하는가
- 한 프로젝트에서 여러 방식이 혼용될 때의 문제

## 전역 상태를 도입하는 기준 ([#5](https://github.com/toss/frontend-fundamentals/discussions/5))

- 도입 기준: props drilling 깊이, 공유하는 상태의 개수, 파생 값 존재 여부
- 전역 vs 지역 구분: 서버 상태, 라우팅 상태, 폼 상태, UI 상태는 각각 다르게 관리
- Context API는 상태 관리 도구가 아니다. props drilling 해결책으로만 쓰는 것은 위험
- Redux vs React Query vs Zustand/Jotai: 전역 상태 라이브러리가 필요한 시점
- 이 토론이 「Props Drilling 지우기」 문서 기여로 이어졌다

## `enum` vs `as const` ([#6](https://github.com/toss/frontend-fundamentals/discussions/6))

- `enum`은 트리 셰이킹이 어렵고, `as const`는 가독성이 떨어질 수 있다
- `const enum`은 인라이닝을 지원하지만 `isolatedModules`가 켜지면 동작이 달라진다
- TypeScript는 JavaScript 친화적 방향으로 이동 중(`--erasableSyntaxOnly`)
- Node.js와 TC39의 움직임: TypeScript 특수 문법의 유지·표준화 가능성

## 한 줄 `if (A) return null;` vs 중괄호 ([#41](https://github.com/toss/frontend-fundamentals/discussions/41))

- 간결함 vs 통일된 스타일
- 중괄호를 쓰면 수정 시 불필요한 diff가 줄어든다
- 한 줄 스타일은 읽는 시선의 흐름을 바꾼다
- ESLint, Biome으로 팀 스타일을 강제하는 것이 현실적 해법

## 불리언 암묵적 변환 `if (!value)` vs 명시적 비교 ([#21](https://github.com/toss/frontend-fundamentals/discussions/21))

- `!value`는 `""`, `undefined`, `null`, `0`을 모두 포함한다. 의도한 조건인지 불분명할 수 있다
- 불리언이 아닌 값의 암묵적 변환은 유지보수 시 혼란을 부른다(예측 가능성)
- 특정 값만 걸러야 하면 `=== undefined`, `=== ""`가 안전하다
- `isNil(value)`, `isString(value)` 같은 헬퍼로 의도를 드러낼 수 있다
