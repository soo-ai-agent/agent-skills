---
name: layer-domain-hooks-use-context
description: >-
  React Native 앱에서 `useContext` 와 Context 를 쓰는 규칙.
  Context 를 만들기 전에 볼 것(props, 훅의 인자), Provider `value` 를 렌더마다 새로 만들지 않는 법, 값마다 좁은 Context 로 나누는 법을 정한다.
  Context 를 만들거나 고치거나 리뷰할 때 사용한다.
  "Context 써도 되나", "Provider", "Context 리렌더", "전역 상태", "props 를 너무 많이 넘긴다" 요청에도 사용한다.
applies-to: [react-native]
---

# `useContext`

Context 를 언제 만들고, 만들 때 무엇을 지키는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-app-main** - 전역 Provider, **layer-domain-hooks-use-state** - 상태를 두는 자리

## 한눈에

- 꼭 지킬 것:
  - props 를 몇 단계 넘긴다는 이유만으로 만들지 않는다.
  - 만들기 전에 사용자에게 알린다.
  - Provider 의 `value` 에 렌더마다 새 객체를 넘기지 않는다.
  - Provider 컴포넌트는 화면을 `children` 으로 받는다.
  - Context 는 그 값을 읽는 훅 하나로 읽는다.

옮겨 온 프로젝트는 Context 를 만들어 쓰지 않는다.  
값은 화면이 훅을 불러 받고, 컴포넌트에는 props 로, 다른 훅에는 인자로 넘긴다.

## 맡는 일

### 쓰는 경우와 쓰지 않는 경우

- 쓴다: 깊이 떨어진 여러 곳이 읽고 드물게 바뀌는 값(테마, 언어).
- 쓰지 않는다: props 를 몇 단계 넘긴다는 이유만으로.
- 먼저 props 로 넘기거나, 안에 그릴 태그를 `children` 으로 넘겨 중간 컴포넌트를 건너뛴다.
- 서버 데이터는 Context 에 담지 않고 서버 캐시에서 읽는다.
- 한 도메인이나 한 화면만 쓰는 값은 전역 Provider 에 두지 않는다.

출처:

- [React `useContext`][ref-use-context]
- [React Context 를 쓰기 전에][before-context]

### Context 를 만들 때

- `value` 가 바뀌면 그 Context 를 읽는 컴포넌트가 모두 다시 렌더된다.
- 객체를 넘겨야 하면 `useMemo` 로 묶어, 안의 값이 바뀔 때만 새 객체가 되게 한다.
- 자주 바뀌는 값과 드물게 바뀌는 값을 한 Context 에 섞지 않고, 값마다 좁은 Context 를 둔다.
- Provider 컴포넌트는 화면을 `children` 으로 받는다.
- Context 는 그 값을 읽는 훅 하나(`useTheme`)로 읽고, 쓰는 곳이 `useContext` 를 직접 부르지 않는다.
- 기본값은 값과 같은 모양으로 두고, 값을 바꾸는 함수는 Provider 밖에서 불리면 오류를 내게 한다.
- Context 와 Provider 는 공용 코드에 두고, `src/app` 의 provider 묶음이 가져와 감싼다.

출처:

- [React 객체와 함수를 넘길 때 다시 렌더 줄이기][context-optimize]
- [React reducer 와 context 로 넓히기][reducer-and-context]

```tsx
// 피할 형태 - 렌더마다 새 객체라서, 값이 그대로여도 읽는 컴포넌트가 모두 다시 렌더된다
<ThemeContext.Provider value={{ theme: theme, setTheme: setTheme }}>

// 이렇게 쓴다
const value: ThemeValue = useMemo((): ThemeValue => ({ theme: theme, setTheme: setTheme }), [theme]);
<ThemeContext.Provider value={value}>
```

## 판단 기준

| 상황                                     | 이렇게 한다                              | 이렇게 하지 않는다                  |
|------------------------------------------|------------------------------------------|-------------------------------------|
| 화면 안의 두 컴포넌트가 같은 값을 쓴다   | 화면이 훅을 한 번 부르고 props 로 넘긴다 | Context 를 만든다                   |
| props 가 여러 단계를 그대로 지나간다     | 안에 그릴 태그를 `children` 으로 넘긴다  | 조합을 피하려고 Context 부터 만든다 |
| 깊이 떨어진 여러 화면이 드문 값을 읽는다 | 사용자에게 알리고 좁은 Context 를 만든다 | 묻지 않고 전역 상태를 만든다        |
| 값이 자주 바뀐다                         | 그 값을 쓰는 화면의 훅에 둔다            | 전역 Provider 에 둔다               |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                     | 어긋나는 규칙                        |
|----------------------------------------------------------|--------------------------------------|
| props 로 넘길 수 있는 값에 Context 를 만들었다           | 먼저 props 와 `children` 으로 넘긴다 |
| Provider `value` 에 렌더마다 새 객체를 넘긴다            | 값은 바뀔 때만 새로 만든다           |
| Provider 가 화면을 `children` 으로 받지 않고 직접 그린다 | Provider 는 `children` 을 받는다     |
| 쓰는 곳이 `useContext` 를 직접 부른다                    | 값을 읽는 훅 하나로 읽는다           |
| Context 에 서버 데이터를 담는다                          | 서버 데이터는 서버 캐시에 둔다       |
| 자주 바뀌는 값과 드문 값을 한 Context 에 담았다          | 값마다 좁은 Context 를 둔다          |

[ref-use-context]: https://react.dev/reference/react/useContext
[before-context]: https://react.dev/learn/passing-data-deeply-with-context#before-you-use-context
[context-optimize]: https://react.dev/reference/react/useContext#optimizing-re-renders-when-passing-objects-and-functions
[reducer-and-context]: https://react.dev/learn/scaling-up-with-reducer-and-context
