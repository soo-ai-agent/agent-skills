---
name: layer-domain-hooks-use-reducer
description: >-
  React Native 앱의 훅에서 여러 사건이 한 상태를 바꿀 때의 규칙.
  다음 상태를 만드는 규칙을 순수 함수에 모으고 갱신 함수로 부르는 법, `useReducer` 를 들이는 기준을 정한다.
  상태를 바꾸는 규칙을 쓰거나 고치거나 리뷰할 때 사용한다.
  "useReducer", "리듀서", "상태 전이", "다음 상태", "핸들러마다 같은 갱신" 요청에도 사용한다.
applies-to: [react-native]
---

# `useReducer`

상태를 바꾸는 규칙을 순수 함수에 모을 때를 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks-use-state** - 상태

## 한눈에

- 꼭 지킬 것:
  - 다음 상태를 만드는 규칙은 순수 함수에 둔다.
  - 그 함수 안에서 요청, 저장, 알림을 하지 않는다.
  - 모든 상태에 `useReducer` 를 쓰지 않는다.

옮겨 온 프로젝트는 `useReducer` 를 쓰지 않는다.  
여러 사건이 한 상태를 바꿀 때는 아래처럼 다음 상태를 만드는 순수 함수와 `useState` 의 갱신 함수를 쓴다.

## 맡는 일

### 다음 상태를 만드는 함수

```ts
function makeLocated(previous: UserLocation, location: LatLng, info: LocationInfo): UserLocation {
  const wasMoving: boolean = previous.status === UserLocationStatus.LOCATED && previous.isMoving;
  const isMoving: boolean = pickIsMoving(wasMoving, info.speed);
  return { status: UserLocationStatus.LOCATED, position: location, isMoving, failureMessage: "" };
}

function makeFailed(previous: UserLocation, failureMessage: string): UserLocation {
  if (previous.status === UserLocationStatus.LOCATED) {
    return { ...previous, failureMessage };
  }
  return { status: UserLocationStatus.FAILED, failureMessage };
}

setUserLocation((previous: UserLocation) => makeLocated(previous, location, info));
setUserLocation((previous: UserLocation) => makeFailed(previous, failureMessage));
```

- 사건마다 "이전 상태와 사건의 값으로 다음 상태를 만드는" 함수를 하나씩 둔다.
- 그 함수는 훅 파일 최상위나 `services` 에 두고, 이전 상태를 제자리에서 고치지 않는다.
- 사건의 콜백은 `setX((previous) => makeNext(previous, 값))` 으로 부른다.
- 상태는 상태 enum 이 든 판별 유니온으로 두어, 상태마다 필요한 값만 갖게 한다.
- 다음 상태를 만드는 함수는 React 없이 바로 테스트한다.

### `useReducer` 를 쓰는 때

- 쓴다: 상태 갱신이 잘못돼 버그가 자주 날 때, 여러 사건이 한 상태를 비슷하게 바꿔 규칙을 한 함수에 모아야 할 때.
- 쓰지 않는다: 값 하나를 그대로 바꾸는 상태.
- 같은 훅에서 `useState` 와 섞어 써도 된다.
- 리듀서는 순수해야 하고, 안에서 요청, 저장, 알림을 하지 않는다.
- 들이기 전에 위의 순수 함수와 갱신 함수로 충분한지 먼저 본다.

출처:

- [React `useReducer`][ref-use-reducer]
- [React 리듀서로 상태 로직 옮기기][reducer]

## 판단 기준

| 상황                                  | 이렇게 한다                                  | 이렇게 하지 않는다              |
|---------------------------------------|----------------------------------------------|---------------------------------|
| 여러 사건이 한 상태를 바꾼다          | 사건마다 다음 상태를 만드는 순수 함수를 둔다 | 콜백마다 같은 갱신을 되풀이한다 |
| 이전 상태에 따라 다음 상태가 달라진다 | 갱신 함수에 그 순수 함수를 넘긴다            | 렌더 때 읽어 둔 값으로 만든다   |
| 값 하나를 그대로 바꾼다               | `useState` 의 setter 를 그대로 쓴다          | 함수나 리듀서를 따로 만든다     |
| 규칙이 많아져 한 곳에 모아야 한다     | `useReducer` 를 들일지 사용자에게 알린다     | 묻지 않고 구조를 바꾼다         |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                            | 어긋나는 규칙                      |
|-----------------------------------------------------------------|------------------------------------|
| 다음 상태를 만드는 함수나 리듀서 안에서 요청, 저장, 알림을 한다 | 다음 상태를 만드는 함수는 순수하다 |
| 다음 상태를 만드는 함수가 이전 상태를 제자리에서 고친다         | 새 값을 만들어 돌려준다            |
| 콜백마다 같은 갱신 코드가 되풀이된다                            | 규칙을 순수 함수에 모은다          |
| 값 하나짜리 상태에 `useReducer` 를 쓴다                         | 모든 상태에 쓰지 않는다            |

[ref-use-reducer]: https://react.dev/reference/react/useReducer
[reducer]: https://react.dev/learn/extracting-state-logic-into-a-reducer
