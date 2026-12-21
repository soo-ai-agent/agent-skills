---
name: layer-domain-hooks-use-ref
description: >-
  React Native 앱의 훅과 컴포넌트에서 `useRef` 를 쓰는 규칙.
  그리는 데 쓰지 않는 값(진행 중 표시, 최신 콜백, 타이머, 취소 도구, WebView)을 두는 법과 렌더 중에 읽거나 쓰지 않는 규칙을 정한다.
  `useRef` 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "useRef", "ref 에 둘까", "값 유지", "두 번 눌림 막기", "최신 콜백" 요청에도 사용한다.
applies-to: [react-native]
---

# `useRef`

그리는 데 쓰지 않지만 렌더 사이에 남아야 하는 값을 어디에 두는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks** - 훅, **layer-domain-hooks-use-effect** - effect

## 한눈에

- 꼭 지킬 것:
  - 그리는 데 쓰지 않는 값만 둔다.
  - 렌더 중에 `ref.current` 를 읽거나 쓰지 않는다.
  - 타입과 처음 값을 반드시 적는다(`useRef<boolean>(false)`).
  - 값을 유지하는 데 `useMemo` 를 쓰지 않는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

- 쓴다: 바꿔도 다시 렌더할 필요가 없는, 그리는 데 쓰지 않는 값.
- 쓰지 않는다: 화면에 그리는 값은 상태에 둔다.
- 쓰지 않는다: 렌더 중에 `ref.current` 를 읽거나 쓰기.

출처:

- [React `useRef`][ref-use-ref]
- [React ref 로 값 참조하기][refs]

### ref 에 두는 값

| 두는 값                 | 이름의 모양      | 읽고 쓰는 곳                         |
|-------------------------|------------------|--------------------------------------|
| 진행 중이라는 표시      | `isSavingRef`    | 누를 때 부르는 함수 안               |
| 한 번 끝낸 일의 표시    | `hasEndedRef`    | 누를 때 부르는 함수 안               |
| 가장 최근의 콜백이나 값 | `onArrivedRef`   | effect 가 쓰고, 구독의 콜백이 읽는다 |
| 세는 값, 마지막 시각    | `lastPressAtRef` | 사건의 콜백 안                       |
| 요청을 취소하는 도구    | `abortRef`       | 요청을 보내는 함수와 정리 함수       |
| 명령을 보낼 뷰(WebView) | `webViewRef`     | effect 와 사건의 콜백                |

```ts
const isSavingRef: RefObject<boolean> = useRef<boolean>(false);

const save = async (): Promise<void> => {
  if (isSavingRef.current) {
    return;
  }

  isSavingRef.current = true;
  try {
    await saveHomeAddress(pick, detail, onSaved);
  } finally {
    isSavingRef.current = false;
  }
};
```

- ref 의 이름은 `Ref` 로 끝낸다.
- 진행 중 표시는 `try` 와 `finally` 로 감싸, 실패해도 반드시 끈다.
- 진행 중이라는 것을 화면에 보여야 하면 ref 가 아니라 상태에 둔다.
- 가장 최근의 콜백을 ref 에 둘 때는 렌더 중이 아니라 effect 안에서 `ref.current` 에 넣는다.
- 뷰에 직접 명령을 보낼 때만 뷰를 ref 로 잡고, 속성과 스타일은 상태로 그린다.
- "한 번 끝낸 일의 표시"는 사용자의 동작으로 불리는 함수 안에서 쓴다.
- effect 가 개발 중에 두 번 도는 것을 감추려고 그 표시를 쓰지 않는다.

출처:

- [React ref 를 쓰는 때][when-to-use-refs]
- [React effect 를 ref 로 막지 않기][effect-twice]

```ts
// 피할 형태 - 렌더 중에 ref 를 읽어 그린다. ref 가 바뀌어도 화면은 다시 그려지지 않는다
return { isSaving: isSavingRef.current, save };
```

## 판단 기준

| 상황                                  | 이렇게 한다                      | 이렇게 하지 않는다                |
|---------------------------------------|----------------------------------|-----------------------------------|
| 그리지 않지만 남아야 하는 값이다      | `useRef` 에 둔다                 | 상태나 `useMemo` 에 둔다          |
| 화면에 그리는 값이다                  | 상태에 둔다                      | `useRef` 에 둔다                  |
| 진행 중에 다시 누른 것을 버려야 한다  | 진행 중 표시를 ref 에 둔다       | 컴포넌트에 누름 횟수 상태를 둔다  |
| 진행 중이라는 것을 버튼에 보여야 한다 | 상태에 두고 `disabled` 로 넘긴다 | ref 를 렌더 중에 읽어 넘긴다      |
| 구독 안에서 최신 콜백을 불러야 한다   | effect 에서 ref 에 콜백을 넣는다 | 렌더 중에 `ref.current` 에 넣는다 |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                     | 어긋나는 규칙                    |
|----------------------------------------------------------|----------------------------------|
| 렌더 중에 `ref.current` 를 읽거나 쓴다                   | 그리는 데 쓰지 않는 값만 둔다    |
| 화면에 그리는 값을 ref 에 둔다                           | 그리는 값은 상태에 둔다          |
| 값을 유지하려고 `useMemo` 를 쓴다                        | 유지할 값은 `useRef` 에 둔다     |
| 진행 중 표시를 `finally` 없이 끈다                       | 실패해도 반드시 끈다             |
| effect 안에서 "이미 돌았다" 표시로 두 번째 실행을 막는다 | 원인을 고치고 표시로 막지 않는다 |
| `useRef` 에 타입 인자나 처음 값이 없다                   | 타입과 처음 값을 반드시 적는다   |

[ref-use-ref]: https://react.dev/reference/react/useRef
[refs]: https://react.dev/learn/referencing-values-with-refs
[when-to-use-refs]: https://react.dev/learn/referencing-values-with-refs#when-to-use-refs
[effect-twice]: https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development
