---
name: layer-features-hooks-use-ref
description: >-
  기능 폴더의 hook 과 컴포넌트에서 `useRef` 를 쓰는 규칙. 그리는 데 쓰지 않는 값(타이머 id, DOM 요소, 한 번 만든 외부
  객체)을 두는 법과 렌더 중에 읽거나 쓰지 않는 규칙을 정한다. `useRef` 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "useRef", "ref 에 둘까", "값 유지" 요청에도 사용한다.
applies-to: [react-web]
---

# `useRef`

그리는 데 쓰지 않지만 렌더 사이에 남아야 하는 값을 어디에 두는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - 그리는 데 쓰지 않는 값만 둔다. 렌더에 필요한 값은 state 에 둔다.
  - 값을 유지하는 데 `useMemo` 를 쓰지 않는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

React 공식 문서가 적은 용도다. 아래 절들과 부딪히면 이것을 따른다.

- 쓴다: 그리는 데 쓰지 않는 값(타이머 id, DOM 요소, 한 번 만든 외부 객체). 바꿔도 다시 렌더되지 않는다
- 쓰지 않는다: 렌더 중에 `ref.current` 를 읽거나 쓰기(처음 한 번 만드는 것만 예외). 렌더에 필요한 값은 state 에 둔다
- 출처: [useRef][ref-use-ref], [ref 로 값 참조][refs]

### 값을 유지할 때

- `useRef` 의 값은 바뀌어도 화면이 다시 그려지지 않는다. `useMemo` 는 React 가 결과를 버릴 수 있으므로 값을 유지하는
  데 쓰지 않는다.
  - 출처: [ref 를 쓰는 때][when-to-use-refs], [useMemo 주의 사항][use-memo-caveats]

## 판단 기준

| 상황                                        | 이렇게 한다      | 이렇게 하지 않는다         |
|---------------------------------------------|------------------|----------------------------|
| 그리지 않지만 남아야 하는 값이다(타이머 id) | `useRef` 에 둔다 | state 나 `useMemo` 에 둔다 |
| 화면에 그리는 값이다                        | state 에 둔다    | `useRef` 에 둔다           |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                   | 어긋나는 규칙                 |
|----------------------------------------|-------------------------------|
| 렌더 중에 `ref.current` 를 읽거나 쓴다 | 그리는 데 쓰지 않는 값만 둔다 |
| 값을 유지하려고 `useMemo` 를 쓴다      | 유지할 값은 `useRef` 에 둔다  |

[ref-use-ref]: https://react.dev/reference/react/useRef
[refs]: https://react.dev/learn/referencing-values-with-refs
[when-to-use-refs]: https://react.dev/learn/referencing-values-with-refs#when-to-use-refs
[use-memo-caveats]: https://react.dev/reference/react/useMemo#caveats
