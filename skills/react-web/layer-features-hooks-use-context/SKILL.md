---
name: layer-features-hooks-use-context
description: >-
  기능 폴더의 hook 과 컴포넌트에서 `useContext` 와 Context 를 쓰는 규칙. Provider `value` 를 렌더마다 새로 만들지 않는
  법, 값마다 좁은 Context 로 나누기, Provider 가 `children` 을 받고 읽는 hook 하나로 읽는 법을 정한다. Context 를
  만들거나 고치거나 리뷰할 때 사용한다. "Context 써도 되나", "Provider", "Context 리렌더" 요청에도 사용한다.
applies-to: [react-web]
---

# `useContext`

Context 를 만들 때 지킬 것을 정한다.

## 한눈에

- 꼭 지킬 것:
  - props 를 몇 단계 넘긴다는 이유만으로 만들지 않는다. 먼저 props 로 넘기거나 JSX 를 `children` 으로 넘긴다.
  - Provider 의 `value` 에 렌더마다 새 객체를 넘기지 않는다.
  - Provider 컴포넌트는 하위 트리를 `children` 으로 받는다.
  - Context 는 그 값을 읽는 hook 하나로 읽는다. 그 hook 은 Provider 밖에서 불리면 오류를 던진다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

React 공식 문서가 적은 용도다. 아래 절들과 부딪히면 이것을 따른다.

- 쓴다: 트리 여러 곳이 읽는 값(테마, 로그인 사용자, 현재 경로)
- 쓰지 않는다: props 를 몇 단계 넘긴다는 이유만으로. 먼저 props 로 넘기거나 JSX 를 `children` 으로 넘긴다
- 출처: [useContext][ref-use-context], [Context][passing-data-deeply]

### Context 를 만들 때

- Provider 의 `value` 가 바뀌면 그 Context 를 읽는 컴포넌트가 모두 다시 그려진다. 렌더마다 새 객체를 넘기지 않는다.  
  객체를 넘겨야 하면 만드는 쪽에서 `useMemo` 로 묶는다. 그러면 안의 값이 바뀔 때만 새 객체가 생긴다.
  - 출처: [객체와 함수를 넘길 때 다시 렌더 줄이기][context-optimize]
- 자주 바뀌는 값과 드물게 바뀌는 값을 한 Context 에 섞지 않는다. 섞으면 드문 값만 읽는 컴포넌트도 자주 다시
  그려진다. 값마다 좁은 Context 를 따로 둔다.
  - 출처: [리듀서와 Context 로 규모 키우기][reducer-and-context]
- Context 값을 쓰는 자식이 `useXxx()` 로 직접 읽는다. 중간 부모가 읽어서 props 로 나눠 주지 않는다.
- Provider 컴포넌트는 하위 트리를 `children` 으로 받는다. 상태를 가진 Provider 가 하위를 직접 그리면 상태가 바뀔
  때 Context 를 읽지 않는 자식까지 모두 다시 그려진다. `children` 은 바깥에서 만든 요소라 그대로 남는다.
- Context 는 그 값을 읽는 hook(`usePostEditor()`) 하나로 읽는다. 그 hook 은 Provider 밖에서 불리면 오류를 던진다.  
  기본값으로 조용히 동작하면 Provider 를 빠뜨린 실수가 드러나지 않는다.

출처: [React Context 로 데이터 깊이 넘기기][passing-data-deeply]

```tsx
// 피할 형태 - 렌더마다 새 객체라서, 값이 그대로여도 읽는 컴포넌트가 모두 다시 그려진다
<PostEditorContext.Provider value={{ post: post, save: save }}>

// 이렇게 쓴다
const editor: PostEditor = useMemo(() => ({ post: post, save: save }), [post, save]);
<PostEditorContext.Provider value={editor}>
```

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 깊이 떨어진 여러 컴포넌트가 같은 값을 읽는다 | 좁은 Context 를 두고 쓰는 자식이 직접 읽는다      | 중간 컴포넌트마다 props 로 넘긴다              |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| Provider `value` 에 렌더마다 새 객체를 넘긴다                 | Context 값은 바뀔 때만 새로 만든다 |
| Provider 가 하위 트리를 `children` 으로 받지 않고 직접 그린다 | Provider 는 `children` 을 받는다   |
| Provider 밖에서 Context 를 읽어도 오류가 나지 않는다          | Context 는 읽는 hook 이 지킨다     |

[passing-data-deeply]: https://react.dev/learn/passing-data-deeply-with-context
[ref-use-context]: https://react.dev/reference/react/useContext
[context-optimize]: https://react.dev/reference/react/useContext#optimizing-re-renders-when-passing-objects-and-functions
[reducer-and-context]: https://react.dev/learn/scaling-up-with-reducer-and-context
