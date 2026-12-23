---
name: layer-features-hooks-use-state
description: >-
  기능 폴더의 hook 과 컴포넌트에서 `useState` 를 쓰는 규칙. 상태를 최소로 두는 원칙(계산되는 값, props, 바뀌지 않는
  값은 상태가 아니다), 상태를 두는 자리(컴포넌트, 공통 부모, Context, 주소), 대상이 바뀌면 `key` 로 처음부터 시작하는
  법을 정한다. 상태를 더하거나 옮기거나 리뷰할 때 사용한다. "상태 어디 둬", "파생 상태", "props 를 상태에", "상태
  끌어올리기" 요청에도 사용한다.
applies-to: [react-web]
---

# `useState`

무엇을 상태로 두고 그 상태를 어디에 두는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - 계산할 수 있는 값과 props 는 상태에 담지 않는다.
  - 상태는 컴포넌트 안 -> 가장 가까운 공통 부모 -> Context 순서로, 필요할 때만 한 칸씩 올린다.
  - 대상이 바뀌면 `useEffect` 로 상태를 비우지 않고 컴포넌트에 `key={대상 id}` 를 준다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

React 공식 문서가 적은 용도다.  
아래 절들과 부딪히면 이것을 따른다.

- 쓴다: 화면에 그리는 값 중 그 컴포넌트가 바꾸는 값.  
  처음 값이 비싸면 초기화 함수로 넘긴다
- 쓰지 않는다: props 나 다른 state 로 계산되는 값.  
  같은 값을 두 state 에 나눠 담기
- 출처: [useState][ref-use-state], [State 구조][choosing-state-structure]

### 상태를 최소로 둔다

상태(state)는 바뀌면 화면을 다시 그리는 값이다.  
상태가 하나 늘면 그 값을 맞춰 줘야 할 곳도 는다.  
그래서 상태는 아래 원칙에 따라 최소로 둔다.  
아래 「상태를 두는 자리」도 이 원칙에서 나온다.

| 원칙                                | 내용                                                                                      |
|-------------------------------------|-------------------------------------------------------------------------------------------|
| 계산할 수 있는 값은 상태가 아니다   | 다른 값으로 계산되는 값은 그릴 때마다 계산한다                                            |
| props 는 상태에 복사하지 않는다     | 복사본은 props 가 바뀌어도 옛 값에 머문다. 처음 값은 컴포넌트를 새로 만들 때 한 번 넣는다 |
| 바뀌지 않는 값은 상태가 아니다      | 한 번 만들어 계속 쓰는 객체는 `useRef` 에 둔다                                            |
| `useEffect` 는 React 밖과 맞출 때만 | 구독, 브라우저 저장소, 외부 위젯이 대상이다. 화면 안의 값끼리 맞추는 데 쓰지 않는다       |

출처:

- [React Effect 가 필요하지 않을 수도 있습니다][you-might-not-need-an-effect]
- [React State 구조 선택하기][choosing-state-structure] (파생값은 계산으로, 중복 state 피하기)
- [props 를 state 에 복사하지 않기][mirror-props]
- [ref 를 쓰는 때][when-to-use-refs]
- 우아한형제들 『우아한 타입스크립트 with 리액트』 「상태를 잘 관리하기 위한 가이드」 ([정리 글, velog @rondido][state-guide])

첫째 원칙: 계산되는 값은 상태에 담지 않고 그릴 때 계산한다.

```ts
// 피할 형태 - 계산되는 값을 상태에 복사하고 effect 로 맞춘다. 렌더가 한 번 더 돌고 값이 한 박자 늦다
const [shownPosts, setShownPosts] = useState<readonly Post[]>([]);
useEffect(() => {
  setShownPosts(filterPosts(posts, keyword));
}, [posts, keyword]);

// 이렇게 쓴다
const shownPosts: readonly Post[] = filterPosts(posts, keyword);
```

둘째 원칙: props 는 상태에 복사하지 않는다.  
처음 값이 필요하면 부모가 `key` 를 준다.

```tsx
// 피할 형태 - props 를 상태에 복사한다. 부모가 다른 글을 넘겨도 입력창은 처음 글의 제목에 머문다
function TitleInput({ post }: { post: Post }): JSX.Element {
  const [title, setTitle] = useState<string>(post.title);
  ...
}

// 이렇게 쓴다 - 부모가 key 를 준다. 글이 바뀌면 새로 만들어지며 처음 값을 한 번 넣는다
<TitleInput key={post.id} post={post} />
```

그 밖에 상태를 줄이는 법:

- 목록에서 고른 항목은 객체가 아니라 id 로 둔다.  
  객체는 렌더 중에 목록에서 찾는다.  
  그러면 목록이 바뀌어도 맞출 일이 없다.  
  사라진 항목은 id 로 찾아지지 않으므로 따로 지우지 않아도 된다.
  - 출처: [state 에 같은 값을 두 번 두지 않기][avoid-duplication]
- 이전 값으로 다음 값을 만드는 갱신은 `setX((previous) => ...)` 로 쓴다.  
  렌더 때 읽어 둔 값은 오래된 값일 수 있다.
  - 출처: [이전 state 로 다음 state 만들기][update-from-previous]
- 처음 값 계산이 무거우면 `useState(() => 처음 값)` 처럼 함수를 넘긴다.  
  값을 넘기면 렌더마다 다시 계산한다.
  - 출처: [처음 state 를 다시 만들지 않기][avoid-recreating-initial]

### 상태를 두는 자리

처음부터 넓게 두지 않는다.  
아래 순서로, 필요할 때만 한 칸씩 올린다.

1. 그 상태를 쓰는 컴포넌트 안 `useState`.
2. 두 컴포넌트가 같은 상태를 봐야 하면 가장 가까운 공통 부모의 `useState`.  
   값은 props 로, 바꾸는 함수는 콜백으로 내린다.
3. 그 값을 읽는 컴포넌트가 둘 이상이고 서로 깊이 떨어져 있을 때만 Context 를 만든다.  
   값을 쓰지 않고 넘기기만 하는 중간 컴포넌트가 둘 이상일 때가 신호다.  
   Context 를 만들기 전에 `children` 으로 조합해 중간 컴포넌트를 건너뛸 수 있는지 먼저 본다.

출처: [컴포넌트 사이에 state 나누기][sharing-state], [Context 를 쓰기 전에][before-context]

이 순서 밖에 두는 값:

| 값                                                        | 두는 곳                                                        |
|-----------------------------------------------------------|----------------------------------------------------------------|
| 새로 고침해도 남아야 하는 값(검색어, 페이지, 탭)          | `useSearchParams` 로 주소                                      |
| 서버 데이터                                               | 서버 캐시. 쓰는 곳마다 같은 조회 옵션으로 `useQuery` 를 부른다 |
| 화면에 보이지 않지만 남아야 하는 값(타이머 id, 외부 객체) | `useRef`                                                       |

- 서버 데이터는 올리지 않는다.  
  같은 조회 옵션으로 부르면 캐시를 함께 쓴다.
  - 출처: [TanStack Query 는 클라이언트 상태를 대신하나요][server-state]
- 컴포넌트 밖 파일 수준 변수(`let selected = ...`)에는 두지 않는다.  
  React 가 모르는 값이라 바뀌어도 화면이 다시 그려지지 않고, 같은 컴포넌트를 두 번 그리면 두 컴포넌트가 이 값을 함께 쓴다.
  - 출처: [컴포넌트를 순수하게 유지하기][pure-side-effects]

#### 대상이 바뀌면 처음부터

대상이 바뀌면 상태를 처음으로 되돌린다.  
다른 글을 고르면 입력값을 비워야 할 때가 그 예다.  
이때 effect 로 비우지 않고 컴포넌트에 `key={대상 id}` 를 준다.  
컴포넌트가 새로 그려지면서 `useState` 초기값부터 다시 시작한다.

출처: [key 로 상태 초기화하기][reset-with-key]

```tsx
// 피할 형태 - effect 로 입력값을 비운다. 한 번은 이전 글의 입력값이 그려진다
useEffect(() => {
  setDraft("");
}, [postId]);

// 이렇게 쓴다 - 부모가 key 를 주면 글이 바뀔 때 입력 상태가 새로 시작한다
<CommentForm key={post.id} postId={post.id} />
```

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 화면 상태를 한 컴포넌트만 쓴다               | 그 컴포넌트 안 `useState` 에 둔다                 | 그 상태 하나로 hook 파일을 만든다              |
| 화면 상태를 두 컴포넌트 이상이 쓴다          | 가장 가까운 공통 부모로 올린다                    | 같은 `useState` hook 을 두 곳에서 부른다       |
| props 나 다른 상태로 계산되는 값이다         | 렌더 중에 계산한다                                | 상태에 담고 `useEffect` 로 맞춘다              |
| props 를 처음 값으로 쓰는 입력이 있다        | 부모가 `key` 를 주고 `useState` 초기값으로 받는다 | props 를 상태에 복사하고 `useEffect` 로 맞춘다 |
| 목록에서 고른 항목을 기억한다                | id 를 상태에 두고 객체는 렌더 중에 찾는다         | 객체를 상태에 담고 `useEffect` 로 맞춘다       |
| 대상이 바뀌면 상태를 처음으로 되돌린다       | 컴포넌트에 `key={대상 id}` 를 준다                | `useEffect` 로 상태를 비운다                   |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| 부모가 `key` 를 주지 않는데 props 를 `useState` 에 복사한다   | props 는 상태에 복사하지 않는다    |
| `useEffect` 안에서 계산한 값을 `setState` 한다                | 계산되는 값은 렌더 중에 계산한다   |
| 같은 `useState` hook 을 두 컴포넌트가 불러 공유하려 한다      | 함께 보는 상태는 공통 부모에 둔다  |
| 컴포넌트 밖 파일 수준 변수에 상태를 둔다                      | 상태는 React 상태에 둔다           |

[reset-with-key]: https://react.dev/learn/preserving-and-resetting-state#option-2-resetting-state-with-a-key
[you-might-not-need-an-effect]: https://ko.react.dev/learn/you-might-not-need-an-effect
[choosing-state-structure]: https://ko.react.dev/learn/choosing-the-state-structure
[ref-use-state]: https://react.dev/reference/react/useState
[state-guide]: https://velog.io/@rondido/Typescript-%EC%9A%B0%EC%95%84%ED%95%9C-%ED%83%80%EC%9E%85%EC%8A%A4%ED%81%AC%EB%A6%BD%ED%8A%B8with.%EB%A6%AC%EC%95%A1%ED%8A%B8#%EC%83%81%ED%83%9C%EB%A5%BC-%EC%9E%98--%EA%B4%80%EB%A6%AC%ED%95%98%EA%B8%B0-%EC%9C%84%ED%95%9C-%EA%B0%80%EC%9D%B4%EB%93%9C
[server-state]: https://tanstack.com/query/latest/docs/framework/react/guides/does-this-replace-client-state
[avoid-duplication]: https://react.dev/learn/choosing-the-state-structure#avoid-duplication-in-state
[mirror-props]: https://react.dev/learn/choosing-the-state-structure#don-t-mirror-props-in-state
[update-from-previous]: https://react.dev/reference/react/useState#updating-state-based-on-the-previous-state
[avoid-recreating-initial]: https://react.dev/reference/react/useState#avoiding-recreating-the-initial-state
[sharing-state]: https://react.dev/learn/sharing-state-between-components
[before-context]: https://react.dev/learn/passing-data-deeply-with-context#before-you-use-context
[when-to-use-refs]: https://react.dev/learn/referencing-values-with-refs#when-to-use-refs
[pure-side-effects]: https://react.dev/learn/keeping-components-pure#side-effects-unintended-consequences
