---
name: layer-domain-hooks-use-state
description: >-
  React Native 앱의 훅에서 `useState` 를 쓰는 규칙.
  상태를 최소로 두는 원칙, 상태를 두는 자리(훅, 화면이 넘기는 props, 화면 params, 기기 저장), 다음 상태를 만드는 법을 정한다.
  상태를 더하거나 옮기거나 리뷰할 때 사용한다.
  "상태 어디 둬", "파생 상태", "props 를 상태에", "상태 끌어올리기", "없음을 어떻게 나타내나" 요청에도 사용한다.
applies-to: [react-native]
---

# `useState`

무엇을 상태로 두고 그 상태를 어디에 두는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks** - 훅, **ts-react** - 상태의 타입

## 한눈에

- 꼭 지킬 것:
  - `useState` 는 훅 안에서 부르고, 화면과 컴포넌트에서는 부르지 않는다.
  - 타입 인자를 반드시 적는다(`useState<string>("")`).
  - 다른 값으로 계산되는 값과 props 는 상태에 담지 않는다.
  - "없음"은 `null` 이 아니라 상태 enum 이나 판별 유니온으로 나타낸다.
  - 이전 값으로 다음 값을 만들 때는 갱신 함수에 순수 함수를 넘긴다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

- 쓴다: 화면에 그리는 값 가운데 사용자의 동작이나 바깥의 사건으로 바뀌는 값.
- 쓰지 않는다: props 나 다른 상태로 계산되는 값, 같은 값을 두 상태에 나눠 담기.
- 쓰지 않는다: 그리는 데 쓰지 않는 값(진행 중 표시, 타이머)은 `useRef` 에 둔다.

출처:

- [React `useState`][ref-use-state]
- [React 상태 구조 고르기][choosing-state-structure]

### 상태를 최소로 둔다

| 원칙                              | 내용                                                    |
|-----------------------------------|---------------------------------------------------------|
| 계산할 수 있는 값은 상태가 아니다 | 렌더 중에 `services` 의 함수로 계산한다                 |
| props 는 상태에 복사하지 않는다   | 처음 값으로만 쓸 때는 인자 이름을 `initial` 로 시작한다 |
| 그리지 않는 값은 상태가 아니다    | `useRef` 에 둔다                                        |
| 같은 값을 두 번 두지 않는다       | 고른 항목은 객체가 아니라 구분하는 값으로 둔다          |

```ts
// 피할 형태 - 계산되는 값을 상태에 복사하고 effect 로 맞춘다
const [trimmedKeyword, setTrimmedKeyword] = useState<string>("");
useEffect((): void => {
  setTrimmedKeyword(keyword.trim());
}, [keyword]);

// 이렇게 쓴다 - 렌더 중에 계산한다
const trimmedKeyword: string = keyword.trim();
```

출처:

- [React Effect 가 필요 없는 경우][you-might-not-need-an-effect]
- [React props 를 상태에 복사하지 않기][mirror-props]

### 처음 값과 다음 값

```ts
const [userLocation, setUserLocation] = useState<UserLocation>(getLastUserLocation);

setUserLocation((previous: UserLocation) => makeLocated(previous, location, info));
```

- 처음 값을 만드는 일이 있으면 값을 넘기지 않고 처음 값을 만드는 함수를 넘긴다.
- 이전 값으로 다음 값을 만들 때는 `setX((previous) => 다음 값)` 으로 쓴다.
- 다음 값을 만드는 규칙은 훅 파일 최상위나 `services` 의 순수 함수로 둔다.
- 처음 값을 만드는 함수와 갱신 함수 안에서 요청, 저장, 알림을 하지 않는다.
- 여러 상태 가운데 하나를 나타낼 때는 상태 enum 이 든 판별 유니온으로 둔다.

```ts
export type HomeAddress =
  | { status: HomeAddressStatus.LOADING }
  | { status: HomeAddressStatus.NONE }
  | { status: HomeAddressStatus.SAVED; place: Place };
```

출처:

- [React 이전 상태로 다음 상태 만들기][update-from-previous]
- [React 처음 상태를 다시 만들지 않기][avoid-recreating-initial]

### 상태를 두는 자리

1. 그 상태를 쓰는 화면이 부르는 훅의 `useState`.
2. 두 컴포넌트가 같은 상태를 봐야 하면 화면이 훅을 한 번 부르고, 값과 바꾸는 함수를 props 로 넘긴다.
3. Context 는 깊이 떨어진 여러 곳이 읽을 때만 만들고, 만들기 전에 사용자에게 묻는다.

이 순서 밖에 두는 값은 아래와 같다.

| 값                                          | 두는 곳                      |
|---------------------------------------------|------------------------------|
| 다음 화면에 넘길 값                         | 화면 params                  |
| 앱을 껐다 켜도 남아야 하는 값               | 기기 저장(`api/*Storage.ts`) |
| 서버 데이터                                 | 서버 캐시(`useQuery`)        |
| 그리지 않지만 남아야 하는 값                | `useRef`                     |
| React 밖에서 여러 곳이 쓰는 마지막 값(위치) | `lib` 의 모듈                |

- 화면에 그리는 상태를 컴포넌트 밖 파일 수준 변수에 두지 않는다.
- 대상이 바뀌어 상태를 처음으로 되돌려야 하면 그 컴포넌트에 `key` 를 준다.

출처:

- [React 컴포넌트 사이에 상태 나누기][sharing-state]
- [React `key` 로 상태 초기화][reset-with-key]

## 판단 기준

| 상황                              | 이렇게 한다                              | 이렇게 하지 않는다                      |
|-----------------------------------|------------------------------------------|-----------------------------------------|
| 화면에 상태가 필요하다            | 훅에 두고 화면이 부른다                  | 화면이나 컴포넌트에 `useState` 를 쓴다  |
| 다른 값으로 계산되는 값이다       | 렌더 중에 계산한다                       | 상태에 담고 `useEffect` 로 맞춘다       |
| 값이 아직 없을 수 있다            | 상태 enum 이 든 판별 유니온으로 둔다     | `null` 이나 `undefined` 를 상태에 둔다  |
| 두 컴포넌트가 같은 상태를 본다    | 화면이 훅을 한 번 부르고 props 로 넘긴다 | 같은 훅을 두 곳에서 부른다              |
| 이전 값에 따라 다음 값이 달라진다 | 갱신 함수에 순수 함수를 넘긴다           | 렌더 때 읽어 둔 값으로 다음 값을 만든다 |
| 대상이 바뀌면 상태를 되돌린다     | 그 컴포넌트에 `key` 를 준다              | `useEffect` 로 상태를 비운다            |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                      | 어긋나는 규칙                     |
|-----------------------------------------------------------|-----------------------------------|
| 화면이나 컴포넌트에 `useState` 가 있다                    | 상태는 훅이 갖는다                |
| `useState` 에 타입 인자가 없다                            | 타입 인자를 반드시 적는다         |
| `useEffect` 안에서 계산한 값을 상태에 넣는다              | 계산되는 값은 렌더 중에 계산한다  |
| `initial` 로 시작하지 않는 인자를 상태의 처음 값으로 쓴다 | props 는 상태에 복사하지 않는다   |
| 상태의 타입에 `null` 이나 `undefined` 가 있다             | "없음"은 상태 enum 으로 나타낸다  |
| 갱신 함수 안에서 요청, 저장, 알림을 한다                  | 갱신 함수는 순수하다              |
| 그리지 않는 값을 `useState` 에 둔다                       | 그리지 않는 값은 `useRef` 에 둔다 |

[ref-use-state]: https://react.dev/reference/react/useState
[choosing-state-structure]: https://react.dev/learn/choosing-the-state-structure
[you-might-not-need-an-effect]: https://react.dev/learn/you-might-not-need-an-effect
[mirror-props]: https://react.dev/learn/choosing-the-state-structure#don-t-mirror-props-in-state
[update-from-previous]: https://react.dev/reference/react/useState#updating-state-based-on-the-previous-state
[avoid-recreating-initial]: https://react.dev/reference/react/useState#avoiding-recreating-the-initial-state
[sharing-state]: https://react.dev/learn/sharing-state-between-components
[reset-with-key]: https://react.dev/learn/preserving-and-resetting-state#option-2-resetting-state-with-a-key
