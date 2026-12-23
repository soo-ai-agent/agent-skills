---
name: layer-features-hooks-use-effect
description: >-
  기능 폴더의 hook 과 컴포넌트에서 `useEffect` 를 쓰는 규칙. React 밖(구독, 타이머, 외부 위젯, 브라우저 API)과 맞출
  때만 쓰는 기준, 쓰기 전에 볼 대안(이벤트 핸들러, `useQuery`, `useSyncExternalStore`), 정리 함수와 의존성 배열을
  정한다. `useEffect` 를 쓰거나 고치거나 리뷰할 때 사용한다. "useEffect 써도 되나", "의존성 배열", "effect 정리"
  요청에도 사용한다.
applies-to: [react-web]
---

# `useEffect`

effect 를 언제 쓰고, 쓸 때 정리 함수와 의존성 배열을 어떻게 적는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - React 밖과 맞추는 일이 아니면 쓰지 않는다.
  - 서버 조회는 effect 안에서 하지 않는다.
  - 정리 함수에서 구독과 타이머를 해제한다.
  - 의존성 배열에는 안에서 읽는 값을 모두 적는다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

React 공식 문서가 적은 용도다. 아래 절들과 부딪히면 이것을 따른다.

- 쓴다: React 밖 시스템(구독, 타이머, 외부 위젯, 브라우저 API)과 맞추기. 정리 함수로 설정을 되돌린다
- 쓰지 않는다: 외부 시스템이 없는 일: 렌더할 값 계산, 사용자 동작 처리, props 가 바뀔 때 state 초기화
- 출처: [useEffect][ref-use-effect], [Effect 가 필요 없을 수도][you-might-not-need-an-effect]

### `useEffect` 와 의존성 배열

쓰기 전에:

- React 밖(구독, 브라우저 저장소, 외부 위젯)과 맞추는 일이 아니면 쓰지 않는다.
- 서버 조회는 effect 안에서 하지 않는다. `useQuery` 가 캐시, 중복 요청, 늦게 온 응답 버리기를 맡는다.
  - 출처: [데이터 가져오기][effect-fetching]
- 클릭, 제출 같은 사용자 동작에 따른 처리는 그 이벤트 핸들러에서 한다. 부모에게 알리는 `onChange` 도 같은 핸들러에서 부른다.  
  effect 가 상태가 바뀐 것을 보고 이어 처리하게 하지 않는다. effect 끼리 서로를 실행시키도록 잇지도 않는다.
  - 출처: [이벤트 핸들러끼리 로직 나누기][event-handler-logic], [부모에게 state 변화 알리기][notify-parent], [계산 사슬][effect-chains]
- 브라우저 API 나 외부 store 의 값을 구독할 때는 `useState` + `useEffect` 대신 `useSyncExternalStore` 를 쓴다. 첫
  렌더부터 값이 맞는다.
  - 출처: [외부 store 구독하기][subscribe-external-store]

쓸 때:

- 정리 함수에서 구독과 타이머를 해제한다.
  - 출처: [개발 모드에서 Effect 가 두 번 실행될 때][effect-twice]
- `useEffect`, `useMemo`, `useCallback` 의 의존성 배열에는 안에서 읽는 값을 모두 적는다.
- 렌더 중에 만든 객체는 렌더마다 새 객체라서, 의존성에 넣으면 effect 가 매번 돈다. 그럴 때는 객체 대신
  원시값(`post.id`)을 적는다.
  - 출처: [반응형 의존성 지정하기][reactive-dependencies], [의도치 않게 바뀌는 값][unintended-dependency]
- 빈 배열은 "처음 한 번" 이 아니라 "아무 값에도 기대지 않는다" 는 선언이다.
  - 출처: [의존성이 빈 Effect 의 뜻][empty-dependencies]

```ts
// 대화방에 연결하고, 방이 바뀌거나 컴포넌트가 사라지면 연결을 끊는다
useEffect(() => {
  const connection: Connection = createConnection(roomId);
  connection.connect();

  // 정리 함수
  return () => {
    connection.disconnect();
  };
}, [roomId]);
```

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 사용자 동작 뒤에 할 일이 있다                | 그 이벤트 핸들러에서 한다                         | 상태 변화를 `useEffect` 로 보고 처리한다       |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| `useEffect` 안에서 서버에 요청한다                            | 서버 조회는 `useQuery` 로 한다     |
| 클릭, 제출 뒤 처리를 `useEffect` 가 이어 받는다               | 사용자 동작은 이벤트 핸들러에서    |
| 의존성 배열에 렌더 중에 만든 객체를 넣었거나 읽는 값이 빠졌다 | 의존성은 읽는 값 전부, 원시값으로  |

[you-might-not-need-an-effect]: https://ko.react.dev/learn/you-might-not-need-an-effect
[ref-use-effect]: https://react.dev/reference/react/useEffect
[effect-fetching]: https://react.dev/learn/you-might-not-need-an-effect#fetching-data
[event-handler-logic]: https://react.dev/learn/you-might-not-need-an-effect#sharing-logic-between-event-handlers
[notify-parent]: https://react.dev/learn/you-might-not-need-an-effect#notifying-parent-components-about-state-changes
[effect-chains]: https://react.dev/learn/you-might-not-need-an-effect#chains-of-computations
[subscribe-external-store]: https://react.dev/learn/you-might-not-need-an-effect#subscribing-to-an-external-store
[effect-twice]: https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development
[reactive-dependencies]: https://react.dev/reference/react/useEffect#specifying-reactive-dependencies
[unintended-dependency]: https://react.dev/learn/removing-effect-dependencies#does-some-reactive-value-change-unintentionally
[empty-dependencies]: https://react.dev/learn/lifecycle-of-reactive-effects#what-an-effect-with-empty-dependencies-means
