---
name: layer-domain-hooks-use-effect
description: >-
  React Native 앱의 훅에서 `useEffect` 와 `useFocusEffect` 를 쓰는 규칙.
  React 밖(구독, 타이머, 기기 기능, WebView)과 맞출 때만 쓰는 기준, 화면이 보이는 동안만 도는 효과, 정리 함수와 의존성 배열을 정한다.
  `useEffect`, `useFocusEffect` 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "useEffect 써도 되나", "의존성 배열", "effect 정리", "화면에 돌아오면 다시", "뒤로 가기 가로채기" 요청에도 사용한다.
applies-to: [react-native]
---

# `useEffect`

effect 를 언제 쓰고, 쓸 때 정리 함수와 의존성 배열을 어떻게 적는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks** - 훅, **layer-domain-hooks-use-ref** - ref

## 한눈에

- 꼭 지킬 것:
  - effect 는 훅 안에서만 쓰고, 화면과 컴포넌트에서는 쓰지 않는다.
  - React 밖과 맞추는 일이 아니면 쓰지 않는다.
  - 서버 조회는 effect 안에서 하지 않고 `useQuery` 로 한다.
  - 화면이 보이는 동안만 해야 하는 일은 `useFocusEffect` 로 한다.
  - 구독, 타이머, 리스너는 정리 함수에서 해제한다.
  - 의존성 배열에는 안에서 읽는 값을 모두 적는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

- 쓴다: React 밖 시스템과 맞추기(위치 구독, 앱 상태, 뒤로 가기, 타이머, 화면 꺼짐 막기, WebView 에 값 보내기).
- 쓰지 않는다: 그릴 값 계산, 사용자 동작 처리, props 가 바뀔 때 상태 되돌리기.
- 쓰지 않는다: 서버 조회는 캐시, 취소, 늦게 온 응답 버리기를 맡는 `useQuery` 로 한다.
- 누르기 같은 사용자 동작 뒤의 처리는 그 동작의 함수에서 하고, 상태가 바뀐 것을 effect 가 보고 이어 하지 않는다.
- effect 끼리 서로를 실행시키도록 잇지 않는다.

출처:

- [React `useEffect`][ref-use-effect]
- [React Effect 가 필요 없는 경우][you-might-not-need-an-effect]

### 정리 함수

```ts
useEffect(() => {
  const timeout: ReturnType<typeof setTimeout> = setTimeout(() => {
    setIsDone(true);
  }, SPLASH_MINIMUM_MS);

  return () => clearTimeout(timeout);
}, []);
```

- 타이머는 `clearTimeout`, `clearInterval` 로, 리스너는 돌려받은 구독의 `remove()` 로 해제한다.
- 붙이기, 떼기, 붙이기를 거쳐도 결과가 한 번 붙인 것과 같아야 한다.
- effect 안에서 기기 저장처럼 취소할 수 없는 비동기 일을 하면, 정리 함수에서 표시를 꺼 늦게 온 결과를 버린다.
- 두 번째 실행을 막으려고 `useRef` 에 "이미 돌았다"를 적지 않는다.

출처:

- [React 개발 모드에서 effect 가 두 번 실행될 때][effect-twice]
- [React Native `AppState`][rn-appstate]
- [React Native `BackHandler`][rn-backhandler]

### 화면이 보이는 동안만

스택에 남아 가려진 화면의 `useEffect` 는 정리되지 않고 계속 돈다.  
화면이 보이는 동안만 해야 하는 일은 `useFocusEffect` 로 한다.

```ts
export function useBackPress(onBackPress: () => void): void {
  const focusEffect: EffectCallback = useCallback(() => {
    const listener: NativeEventSubscription = BackHandler.addEventListener("hardwareBackPress", () => {
      onBackPress();
      return true;
    });
    return () => listener.remove();
  }, [onBackPress]);
  useFocusEffect(focusEffect);
}
```

```ts
const focusEffect: EffectCallback = useCallback(() => {
  let isActive: boolean = true;
  void readHomeAddress().then((stored: StoredHomeAddress): void => {
    if (isActive) {
      setHomeAddress(stored);
    }
  });
  return () => {
    isActive = false;
  };
}, []);
useFocusEffect(focusEffect);
```

- `useFocusEffect` 에 넘기는 함수는 `useCallback` 으로 감싼다.
- 감싸지 않으면 렌더마다 effect 가 다시 돈다.
- 정리 함수는 화면이 가려지거나 사라질 때, 그리고 의존성이 바뀔 때 불린다.
- 다른 화면에서 돌아왔을 때 다시 읽어야 하는 값(기기 저장)은 `useFocusEffect` 에서 읽는다.
- 뒤로 가기를 가로채면 리스너가 `true` 를 돌려준다.

출처:

- [React Navigation `useFocusEffect`][nav-focus-effect]
- [React Navigation 화면의 생명 주기][nav-lifecycle]

### 의존성 배열

- `useEffect`, `useCallback`, `useMemo` 의 의존성 배열에는 안에서 읽는 값을 모두 적는다.
- lint 의 의존성 경고를 주석으로 끄지 않는다.
- 렌더 중에 만든 객체와 함수는 렌더마다 새 값이라, 의존성에 넣으면 effect 가 매번 돈다.
- 객체 대신 그 안의 원시값을 적거나, 넘기는 쪽에서 `useCallback` 으로 함수를 같게 유지한다.
- effect 를 다시 돌리지 않고 가장 최근의 콜백을 불러야 하면 콜백을 ref 에 두고 effect 로 맞춘다.
- 빈 배열은 "처음 한 번"이 아니라 "아무 값에도 기대지 않는다"는 선언이다.

```ts
const onArrivedRef: RefObject<() => void> = useRef<() => void>(onArrived);

useEffect(() => {
  onArrivedRef.current = onArrived;
}, [onArrived]);
```

출처:

- [React 의도치 않게 바뀌는 값][unintended-dependency]
- [React 의존성이 빈 effect 의 뜻][empty-dependencies]

## 판단 기준

| 상황                                    | 이렇게 한다                                   | 이렇게 하지 않는다                         |
|-----------------------------------------|-----------------------------------------------|--------------------------------------------|
| 사용자 동작 뒤에 할 일이 있다           | 그 동작의 함수에서 한다                       | 상태 변화를 `useEffect` 로 보고 처리한다   |
| 서버에서 값을 받는다                    | `useQuery` 로 받는다                          | `useEffect` 안에서 요청한다                |
| 화면이 보일 때만 구독한다               | `useFocusEffect` 와 `useCallback` 을 쓴다     | `useEffect` 로 구독한다                    |
| 화면에 돌아오면 저장된 값을 다시 읽는다 | `useFocusEffect` 에서 읽고 늦은 결과를 버린다 | 처음 한 번만 읽는다                        |
| 최신 콜백을 구독 안에서 부른다          | 콜백을 ref 에 두고 effect 로 맞춘다           | 콜백을 의존성에 넣어 구독을 매번 다시 건다 |
| effect 가 개발 중에 두 번 돈다          | 정리 함수를 고친다                            | `useRef` 표시로 두 번째 실행을 막는다      |

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
[ -d src ] || { echo "실패: src 가 없어 검사하지 못했다"; exit 1; }
failed=0
outside=$(grep -rnE '(^|[^A-Za-z_.])use(Effect|LayoutEffect|FocusEffect)[(<]' src --include='*.ts' --include='*.tsx' \
  | grep -vE '^src/[A-Za-z]+/hooks/')
if [ -n "$outside" ]; then
  echo "들어 있다: 훅 밖에서 effect 를 쓴다"
  echo "$outside"
  failed=1
fi
disabled=$(grep -rnE 'eslint-disable.*(exhaustive-deps|rules-of-hooks)' src)
if [ -n "$disabled" ]; then
  echo "들어 있다: 훅의 lint 규칙을 주석으로 껐다"
  echo "$disabled"
  failed=1
fi
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

- 정리 함수가 빠졌는지, effect 안에서 요청하는지는 명령으로 가릴 수 없어 눈으로 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                   | 어긋나는 규칙                                 |
|--------------------------------------------------------|-----------------------------------------------|
| 화면이나 컴포넌트에 `useEffect` 가 있다                | effect 는 훅 안에서만 쓴다                    |
| `useEffect` 안에서 서버에 요청한다                     | 서버 조회는 `useQuery` 로 한다                |
| 누른 뒤의 처리를 `useEffect` 가 이어 받는다            | 사용자 동작은 그 동작의 함수에서 처리한다     |
| 구독, 타이머, 리스너를 해제하는 정리 함수가 없다       | 정리 함수에서 해제한다                        |
| `useFocusEffect` 에 `useCallback` 없이 함수를 넘긴다   | 넘기는 함수는 `useCallback` 으로 감싼다       |
| 화면이 보일 때만 필요한 구독을 `useEffect` 로 건다     | 화면이 보이는 동안의 일은 `useFocusEffect` 다 |
| 의존성 배열에 읽는 값이 빠졌거나 lint 를 주석으로 껐다 | 의존성에는 읽는 값을 모두 적는다              |
| `useEffect` 안에서 계산한 값을 상태에 넣는다           | 계산되는 값은 렌더 중에 계산한다              |
| effect 가 두 번 도는 것을 `useRef` 표시로 막는다       | 원인을 고치고 표시로 막지 않는다              |

[ref-use-effect]: https://react.dev/reference/react/useEffect
[you-might-not-need-an-effect]: https://react.dev/learn/you-might-not-need-an-effect
[effect-twice]: https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development
[unintended-dependency]: https://react.dev/learn/removing-effect-dependencies#does-some-reactive-value-change-unintentionally
[empty-dependencies]: https://react.dev/learn/lifecycle-of-reactive-effects#what-an-effect-with-empty-dependencies-means
[nav-focus-effect]: https://reactnavigation.org/docs/7.x/use-focus-effect
[nav-lifecycle]: https://reactnavigation.org/docs/7.x/navigation-lifecycle
[rn-appstate]: https://reactnative.dev/docs/appstate
[rn-backhandler]: https://reactnative.dev/docs/backhandler
