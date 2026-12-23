---
name: layer-features-hooks-use-memo
description: >-
  기능 폴더의 hook 과 컴포넌트에서 `useMemo`, `useCallback` 을 쓰는 규칙. 둘을 성능 최적화로만 쓰는 기준(느린 계산,
  `memo` 자식에게 넘길 때, 다른 hook 의 의존성)과 Context `value` 를 묶는 때를 정한다. `useMemo`, `useCallback` 을
  쓰거나 고치거나 리뷰할 때 사용한다. "useMemo 써야 하나", "useCallback", "메모이제이션" 요청에도 사용한다.
applies-to: [react-web]
---

# `useMemo`, `useCallback`

계산 결과와 함수를 렌더 사이에 같게 유지하는 두 hook 을 언제 쓰는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - 성능 최적화로만 쓴다. 없애면 동작하지 않는 코드라면 원인부터 고친다.
  - 간단한 계산을 감싸지 않는다. 비교와 저장 비용만 는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

React 공식 문서가 적은 용도다. 아래 절들과 부딪히면 이것을 따른다.

- `useMemo`
  - 쓴다: 눈에 띄게 느린 계산이고 의존성이 드물게 바뀔 때, `memo` 자식에게 넘길 때, 다른 hook 의 의존성으로 쓸 때
  - 쓰지 않는다: 위 세 경우 밖. 없으면 동작하지 않는 코드(값을 유지하는 데 기대기)
  - 출처: [useMemo][ref-use-memo]
- `useCallback`
  - 쓴다: `memo` 자식에게 함수를 넘길 때, 그 함수를 다른 hook 의 의존성으로 쓸 때
  - 쓰지 않는다: 위 두 경우 밖. 없으면 동작하지 않는 코드
  - 출처: [useCallback][ref-use-callback]

### 쓰는 때

- `useMemo`, `useCallback` 은 위 표의 경우에만 쓴다. 간단한 계산을 감싸면
  비교와 저장 비용만 는다.
  - 출처: [useMemo 를 어디에나 써야 하나][use-memo-everywhere], [useCallback 을 어디에나 써야 하나][use-callback-everywhere]
- `useMemo`, `useCallback`, `memo` 는 성능 최적화로만 쓴다. 없애면 동작하지 않는 코드라면 원인부터 고친다.
  - 출처: [useMemo 를 어디에나 써야 하나][use-memo-everywhere]
- Context `value` 를 `useMemo`, `useCallback` 으로 묶는 것도 위 `useMemo` 의 "`memo` 자식에게 넘길 때" 와 같은
  최적화다. 앱이 커서 Context 를 읽는 곳이 많을 때 쓴다.

## 판단 기준

| 상황                              | 이렇게 한다     | 이렇게 하지 않는다         |
|-----------------------------------|-----------------|----------------------------|
| 계산이 간단하다                   | 그대로 계산한다 | `useMemo` 로 감싼다        |
| `useMemo` 를 빼면 동작이 달라진다 | 원인을 고친다   | `useMemo` 로 값을 유지한다 |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                                          | 어긋나는 규칙                |
|-------------------------------------------------------------------------------|------------------------------|
| 간단한 계산을 `useMemo` 로 감쌌다                                             | 눈에 띄게 느린 계산에만 쓴다 |
| `useMemo`, `useCallback` 을 빼면 동작하지 않는다                              | 성능 최적화로만 쓴다         |
| `memo` 자식에게 넘기지도, hook 의존성도 아닌 함수를 `useCallback` 으로 감쌌다 | 표의 두 경우에만 쓴다        |

[ref-use-memo]: https://react.dev/reference/react/useMemo
[ref-use-callback]: https://react.dev/reference/react/useCallback
[use-memo-everywhere]: https://react.dev/reference/react/useMemo#should-you-add-usememo-everywhere
[use-callback-everywhere]: https://react.dev/reference/react/useCallback#should-you-add-usecallback-everywhere
