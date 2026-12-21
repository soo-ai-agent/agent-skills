---
name: layer-domain-hooks-use-memo
description: >-
  React Native 앱의 훅에서 `useMemo`, `useCallback` 을 쓰는 규칙.
  둘을 성능 최적화로만 쓰는 기준(느린 계산, 다른 훅의 의존성, `useFocusEffect` 에 넘길 함수, `memo` 자식)을 정한다.
  `useMemo`, `useCallback` 을 쓰거나 고치거나 리뷰할 때 사용한다.
  "useMemo 써야 하나", "useCallback", "메모이제이션", "렌더마다 새 객체" 요청에도 사용한다.
applies-to: [react-native]
---

# `useMemo`, `useCallback`

계산 결과와 함수를 렌더 사이에 같게 유지하는 두 훅을 언제 쓰는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks** - 훅, **layer-domain-hooks-use-effect** - 의존성 배열

## 한눈에

- 꼭 지킬 것:
  - 성능 최적화로만 쓰고, 없애면 동작하지 않는 코드라면 원인부터 고친다.
  - 간단한 계산을 감싸지 않는다.
  - 타입 인자를 적는다(`useMemo<HomeMap>(...)`).
  - 의존성 배열에는 안에서 읽는 값을 모두 적는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

| 훅            | 쓴다                                                        | 쓰지 않는다                       |
|---------------|-------------------------------------------------------------|-----------------------------------|
| `useMemo`     | 눈에 띄게 느린 계산, 다른 훅의 의존성이 되는 객체와 배열    | 간단한 계산, 값을 유지하려는 용도 |
| `useCallback` | 다른 훅의 의존성이 되는 함수, `useFocusEffect` 에 넘길 함수 | 그 밖의 함수                      |

- 느린 계산의 예는 경로의 점마다 거리를 구하는 계산이다.
- 훅이 돌려준 객체나 함수가 다른 훅의 의존성으로 쓰이면, 렌더마다 새 값이 되지 않게 묶는다.
- `memo` 로 감싼 컴포넌트에 넘길 때도 쓰지만, `memo` 는 Profiler 로 잰 뒤에만 더한다.
- `useMemo` 안의 계산은 `services` 의 순수 함수를 부른다.

```ts
export function useHomeMap(userLocation: UserLocation): HomeMap {
  return useMemo<HomeMap>(() => getHomeMap(userLocation), [userLocation]);
}
```

```ts
const open: () => void = useCallback((): void => setIsOpen(true), []);
const close: () => void = useCallback((): void => setIsOpen(false), []);
```

출처:

- [React `useMemo`][ref-use-memo]
- [React `useCallback`][ref-use-callback]
- [React Navigation `useFocusEffect`][nav-focus-effect]

### 쓰는 때

- 간단한 계산을 감싸면 비교와 저장 비용만 는다.
- `useMemo` 는 React 가 결과를 버릴 수 있으므로, 값을 유지해야 하면 `useRef` 나 상태에 둔다.
- `useMemo`, `useCallback` 을 빼면 동작이 달라지는 코드는 원인부터 고친다.
- 받는 쪽이 `memo` 가 아니고 의존성으로도 쓰이지 않으면, 묶어도 자식은 어차피 다시 렌더된다.

출처:

- [React `useMemo` 를 어디에나 써야 하나][use-memo-everywhere]
- [React `useCallback` 을 어디에나 써야 하나][use-callback-everywhere]

## 판단 기준

| 상황                                   | 이렇게 한다                | 이렇게 하지 않는다          |
|----------------------------------------|----------------------------|-----------------------------|
| 계산이 간단하다                        | 그대로 계산한다            | `useMemo` 로 감싼다         |
| 훅이 준 객체가 다른 훅의 의존성이 된다 | `useMemo` 로 묶는다        | 렌더마다 새 객체를 돌려준다 |
| 함수를 `useFocusEffect` 에 넘긴다      | `useCallback` 으로 감싼다  | 렌더마다 새 함수를 넘긴다   |
| `useMemo` 를 빼면 동작이 달라진다      | 원인을 고친다              | `useMemo` 로 값을 유지한다  |
| 렌더가 느려 보인다                     | Profiler 로 잰 뒤에 묶는다 | 재지 않고 모두 묶는다       |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                         | 어긋나는 규칙                       |
|--------------------------------------------------------------|-------------------------------------|
| 간단한 계산을 `useMemo` 로 감쌌다                            | 눈에 띄게 느린 계산에만 쓴다        |
| `useMemo`, `useCallback` 을 빼면 동작하지 않는다             | 성능 최적화로만 쓴다                |
| 의존성도 `memo` 자식도 아닌 함수를 `useCallback` 으로 감쌌다 | 표의 경우에만 쓴다                  |
| 값을 유지하려고 `useMemo` 를 쓴다                            | 유지할 값은 `useRef` 나 상태에 둔다 |
| `useMemo` 안에 계산을 길게 썼다                              | 계산은 `services` 의 함수를 부른다  |
| 의존성 배열에 읽는 값이 빠졌다                               | 의존성에는 읽는 값을 모두 적는다    |

[ref-use-memo]: https://react.dev/reference/react/useMemo
[ref-use-callback]: https://react.dev/reference/react/useCallback
[use-memo-everywhere]: https://react.dev/reference/react/useMemo#should-you-add-usememo-everywhere
[use-callback-everywhere]: https://react.dev/reference/react/useCallback#should-you-add-usecallback-everywhere
[nav-focus-effect]: https://reactnavigation.org/docs/7.x/use-focus-effect
