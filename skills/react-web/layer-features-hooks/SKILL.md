---
name: layer-features-hooks
description: >-
  기능 폴더의 hook(`src/features/<기능>/hooks/`) 작성 규칙. 컴포넌트가 그릴 값을 만드는 hook 을 언제 만들고, 이름을
  어떻게 짓고, 무엇을 돌려주는지 정한다.
  hook 을 쓰거나 고치거나 리뷰할 때 사용한다. "hook 으로 뺄까", "검색어 상태" 요청에도 사용한다.
applies-to: [react-web]
---

# hook

hook 은 컴포넌트가 그릴 값을 만든다.  
조회, 변경, 이동, 목록 계산을 컴포넌트 대신 맡고, 컴포넌트에는 그릴 값과 버튼이 부를 함수만 돌려준다.

features 계층(`src/features/<기능>/`)의 한 부분이다. 업무 기능 하나에 속한 코드를 한 폴더에 모은다.  
import 흐름 `공용 코드 -> features -> app` 의 가운데다.  
feature 는 공용 코드만 import 하고, 다른 feature 와 app 은 import 하지 않는다.  
두 feature 가 한 화면에 필요하면 라우트 화면이 둘을 조립한다.

## 목차

- [한눈에](#한눈에)
- [feature 폴더](#feature-폴더)
- [맡는 파일](#맡는-파일)
  - [`src/features/<기능>/hooks/use-<이름>`](#srcfeatures기능hooksuse-이름)
- [맡는 일](#맡는-일)
  - [hook 을 만드는 때](#hook-을-만드는-때)
  - [hook 을 부르는 법과 이름](#hook-을-부르는-법과-이름)
  - [돌려주는 값](#돌려주는-값)
  - [그 밖의 React hook](#그-밖의-react-hook)
- [모르는 것](#모르는-것)
- [위아래와 잇는 자리](#위아래와-잇는-자리)
- [StrictMode](#strictmode)
- [라이브러리는 공식 문서 모양으로 쓴다](#라이브러리는-공식-문서-모양으로-쓴다)
- [판단 기준](#판단-기준)
- [작업 순서](#작업-순서)
  - [쓰는 순서](#쓰는-순서)
  - [끝내기 전](#끝내기-전)
- [끝내기 전 검사](#끝내기-전-검사)
- [적발 신호](#적발-신호)

## 한눈에

- 맡는 파일: `src/features/<기능>/hooks/use-<이름>`. 파일 하나에 hook 하나.
- 하는 일: 컴포넌트가 그릴 값과 버튼이 부를 함수를 만든다. 상태, 조회, 변경, 계산 호출을 여기에 둔다.
- 꼭 지킬 것:
  - 조회, 변경, 이동, 목록 계산은 컴포넌트가 아니라 hook 에 둔다.
  - 조회는 두 단으로 나눈다. `use-get-<자원>` 이 `useQuery` 를 부르고, 컴포넌트의 hook 이 그 결과를 `status` 로
    나눈 이름 붙인 타입으로 바꿔 돌려준다.

코드마다 둘 곳:

| 이런 코드가 있으면                           | 둘 곳                                                 |
|----------------------------------------------|-------------------------------------------------------|
| `useQuery`                                   | 조회 hook `hooks/use-get-<자원>.ts`                   |
| `useMutation`, 이동, 목록 계산, 조회 상태    | 그 컴포넌트의 hook `hooks/use-<컴포넌트>.ts`          |
| 한 컴포넌트만 쓰는 열림, 펼침 상태           | 컴포넌트 안 `useState`. hook 을 만들지 않는다         |
| 두 컴포넌트가 함께 보는 상태                 | 가장 가까운 공통 부모의 `useState`                    |
| 새로 고침해도 남아야 하는 검색어, 페이지, 탭 | 주소. `useSearchParams` 를 쓰는 hook                  |

## feature 폴더

```text
src/features/<기능>/
├─ api/          자원 하나에 파일 하나. 조회 옵션(queryOptions)과 변경 요청 함수
├─ components/   이 기능의 화면 조각. 목록, 상세, 버튼과 창
├─ hooks/        컴포넌트가 그릴 값을 만드는 hook. 상태, 조회, 변경, 계산 호출
├─ types/        이 기능의 타입
└─ utils/        이 기능의 계산. React 를 모르는 순수 함수
```

필요한 폴더만 만든다. `index.ts` 로 다시 내보내지 않고 파일을 직접 import 한다.

```text
라우트 화면 -> components -> hooks -> api/ -> 공용 코드의 HTTP 창구
                   |           |
                   |           +-> utils/, types/
                   +-> types/
```

- 값은 위에서 아래로 props 로 내려가고, 사건은 콜백으로 위로 올라간다. 아래 폴더는 위 폴더를 import 하지 않는다.
  - 출처: [React 로 생각하기: 역방향 데이터 흐름][inverse-data-flow]
- 서버 데이터는 서버 캐시 하나에만 둔다. 화면 상태에 복사하지 않는다.
  - 출처: [TanStack Query 는 클라이언트 상태를 대신하나요][server-state]
- 서버 데이터가 필요한 컴포넌트는 자기 hook 으로 자기 데이터를 직접 받는다. 부모가 한 번에 받아 나눠 주지 않는다.
- 조회, 변경, 이동, 목록 계산은 컴포넌트에 쓰지 않고 hook 과 `utils/` 로 뺀다. 그 컴포넌트만 쓰는 화면 상태(`useState`)와
  값 하나를 표시용으로 바꾸는 `utils/` 호출은 컴포넌트 안에 둔다.

폴더를 고르는 순서:

1. 화면에 그리는 JSX 면 컴포넌트.
2. 조회, 변경, 이동, 목록 계산 호출이거나 두 컴포넌트 이상이 함께 쓰는 상태면 hook.
3. 서버 요청, 조회 옵션, React 를 모르는 계산, 타입이면 요청, 타입, 계산.

두 폴더에 걸치면 아래 폴더(3 -> 2 -> 1 순서로 아래다)에 둔다. 아래에 두면 위 폴더가 그것을 쓸 수 있지만, 반대는
import 방향을 깬다. 쓰는 순서도 아래 폴더부터다: `types/` -> `api/` -> `utils/` -> `hooks/` -> `components/`, 화면 배치는
라우트 화면이 한다.

## 맡는 파일

### `src/features/<기능>/hooks/use-<이름>`

파일 하나에 hook 하나를 둔다. hook 은 하는 일에 따라 세 가지이고, 이름 짓는 법이 다르다.

| 종류                         | 파일 이름                     | 예시                                    |
|------------------------------|-------------------------------|-----------------------------------------|
| 조회 하나를 받는다           | `use-get-<자원>.ts`           | 아래 「조회 하나를 받는 hook」          |
| 컴포넌트 하나가 그릴 값      | `use-<컴포넌트 파일 이름>.ts` | 아래 「컴포넌트 하나가 그릴 값」        |
| 여러 컴포넌트가 함께 쓰는 값 | 다루는 값의 이름              | 아래 「여러 컴포넌트가 함께 쓰는 값」   |

#### 조회 하나를 받는 hook

`use-get-<자원>.ts` 는 `useQuery` 를 부르고 조회 결과를 그대로 돌려준다. 상태를 나누거나 계산하지 않는다.  
같은 자원을 쓰는 hook 이 모두 이 hook 을 불러 같은 캐시를 쓴다.

출처: [TanStack Query Query Options][query-options]

```ts
// hooks/use-get-posts.ts
export function useGetPosts(): UseQueryResult<readonly Post[], Error> {
  return useQuery(postsOptions());
}
```

#### 컴포넌트 하나가 그릴 값

목록 컴포넌트 `post-list.tsx` 의 hook 이다. 조회 상태 나누기, 검색어 읽기, 거르기를 hook 이 하고, 컴포넌트에는
`status` 로 나눈 값 하나만 돌려준다.

출처: [TanStack Query Queries][queries]

```ts
// hooks/use-post-list.ts
export type PostListView =
  | { readonly status: "pending" }
  | { readonly status: "error"; readonly retry: () => void }
  | { readonly status: "success"; readonly posts: readonly Post[] };

export function usePostList(): PostListView {
  const filter: PostFilter = usePostFilter();
  const postsQuery: UseQueryResult<readonly Post[], Error> = useGetPosts();

  function retry(): void {
    void postsQuery.refetch();
  }

  // 아직 받는 중이다
  if (postsQuery.isPending) {
    return { status: "pending" };
  }
  // 한 번도 받지 못하고 실패했다
  if (postsQuery.isLoadingError) {
    return { status: "error", retry: retry };
  }
  // 받았다. 검색어로 거른 목록을 돌려준다
  const posts: readonly Post[] = filterPosts(postsQuery.data, filter.keyword);
  return { status: "success", posts: posts };
}
```

이른 `return` 아래에서 그 `return` 으로 좁힌 값을 쓰는 안쪽 함수는 화살표 함수로 쓴다.
`function` 선언은 hook 맨 위에 적은 것으로 취급되어 좁혀진 타입을 잃고, tsc 가 오류를 낸다.
위 `retry` 처럼 좁힌 값을 쓰지 않는 함수는 `function` 선언으로 쓴다.

```ts
if (postsQuery.isPending || postsQuery.isLoadingError) {
  return { status: "pending" };
}
// function 선언으로 쓰면 postsQuery.data 가 없을 수 있다는 오류가 난다
const archiveAll: () => void = (): void => {
  archiveMutation.mutate(postsQuery.data);
};
```

컴포넌트는 hook 을 한 번 부르고, `status` 를 보고 무엇을 그릴지 고른다.

```tsx
// components/post-list.tsx 안
const view: PostListView = usePostList();
if (view.status === "pending") {
  return <QueryLoading />;
}
```

#### 여러 컴포넌트가 함께 쓰는 값

목록과 검색창이 같은 검색어를 쓴다.
검색어는 새로 고침해도 남아야 하므로 주소에 두고, 읽기와 바꾸기를 hook 하나에 모은다.

출처: [React Router `useSearchParams`][use-search-params], [React 커스텀 Hook 으로 로직 재사용하기][custom-hooks]

```ts
// hooks/use-post-filter.ts
export type PostFilter = {
  readonly keyword: string;
  readonly changeKeyword: (keyword: string) => void;
};

export function usePostFilter(): PostFilter {
  const [searchParams, setSearchParams]: ReturnType<typeof useSearchParams> = useSearchParams();
  // 주소에 검색어가 없으면 빈 문자열이 검색어다
  const keyword: string = searchParams.get("keyword") ?? "";

  function changeKeyword(nextKeyword: string): void {
    setSearchParams({ keyword: nextKeyword });
  }

  return { keyword: keyword, changeKeyword: changeKeyword };
}
```

검색창도 같은 hook 을 부른다. 값이 주소에 있으므로 목록과 검색창이 같은 값을 본다.

```tsx
// components/post-search-input.tsx 안
const filter: PostFilter = usePostFilter();

function handleChange(event: ChangeEvent<HTMLInputElement>): void {
  filter.changeKeyword(event.target.value);
}

return <input type="search" value={filter.keyword} onChange={handleChange} />;
```

#### 테스트

주소를 쓰는 hook 은 메모리 라우터 안에서 `renderHook` 으로 검사한다.

출처: [Testing Library `renderHook`][render-hook]

```tsx
// hooks/use-post-filter.test.tsx
function Router({ children }: { children: ReactNode }): JSX.Element {
  return <MemoryRouter initialEntries={["/posts?keyword=react"]}>{children}</MemoryRouter>;
}

it("주소의 검색어를 읽고, 바꾼 검색어를 다시 읽는다", () => {
  const { result } = renderHook(() => usePostFilter(), { wrapper: Router });
  expect(result.current.keyword).toBe("react");

  act(() => result.current.changeKeyword("router"));

  expect(result.current.keyword).toBe("router");
});
```

## 맡는 일

### hook 을 만드는 때

만든다:

- 서버에서 자원 하나를 받는다. 이름은 `use-get-<자원>.ts` 다.
- 컴포넌트에 조회, 변경, 이동, 목록 계산이 있다. 이름은 `use-<컴포넌트 파일 이름>.ts` 다. 이 일과 함께 쓰이는
  상태(저장할 입력값 등)도 그 hook 에 둔다.
- 두 컴포넌트가 주소나 서버 캐시에 둔 같은 값을 쓴다(`use-post-filter.ts`).

만들지 않는다:

- 한 컴포넌트만 쓰는 화면 상태(열림, 펼침). 컴포넌트 안 `useState` 에 둔다.
- `useState` 를 두 컴포넌트가 함께 보게 하려는 hook. 같은 hook 을 두 곳에서 부르면 `useState` 는 부른 곳마다 따로
  생겨 값이 갈라진다. 가장 가까운 공통 부모의 `useState` 로 올린다.
  - 출처: [커스텀 Hook 은 상태가 아니라 상태 로직을 나눈다][share-logic-not-state]

나누는 기준:

- hook 을 나눌지는 줄 수나 돌려주는 값의 개수가 아니라 고칠 이유로 정한다.
- 서로 상관없는 값 여럿을 한 hook 이 다 맡으면 값마다 나눈다.
- 한 자원의 변경들은 한 hook 에 묶어 둔다. 그 hook 이 목록도 돌려주면 `use-get-<자원>` 을 불러 받는다.

### hook 을 부르는 법과 이름

- hook 은 컴포넌트나 다른 hook 의 맨 위에서만 부른다. React 는 hook 을 부른 순서로 상태를 짝짓는다. 조건문,
  반복문, 이른 `return` 뒤에서 부르면 순서가 어긋나 엉뚱한 값을 돌려준다.
  - 출처: [Hook 은 최상위에서만 부른다][hooks-top-level]
- 이벤트 핸들러 안에서 hook 을 부르지 않는다. 핸들러는 렌더가 아니라 사용자 동작 때 불리므로 순서를 지킬 수 없다.
  클래스 컴포넌트에서도 부르지 않는다. hook 은 함수 컴포넌트와 다른 hook 안에서만 동작한다.
  - 출처: [Hook 은 최상위에서만 부른다][hooks-top-level]
- hook 은 함수 컴포넌트와 사용자 정의 hook 안에서만 부른다. 일반 JavaScript 함수에서는 부르지 않는다. 그래야
  컴포넌트의 상태 로직이 어디에 있는지 코드에서 바로 보인다.
  - 출처: [Hook 은 React 함수에서만 부른다][hooks-react-functions]
- 이름은 `use` 로 시작한다. 안에서 hook 을 부르지 않는 계산은 hook 이 아니므로 `use` 를 붙이지 않고 `utils/` 의
  함수로 둔다.
  - 출처: [Hook 이름은 `use` 로 시작한다][hook-names], [렌더 중 부르는 함수에 모두 `use` 를 붙이나][use-prefix]

### 돌려주는 값

무엇을 돌려주나:

- 돌려주는 값에는 이름 붙인 타입을 적는다.
- `use-get-<자원>` 은 `useQuery(xxxOptions())` 결과를 그대로 돌려준다. 컴포넌트의 hook 은 그 결과를 불러오는 중,
  실패, 다 받음의 `status` 로 나눠 돌려준다. 다 받음에는 그릴 값만 담는다.
  - 출처: [TanStack Query Query Options][query-options], [TanStack Query Queries][queries]
- 버튼과 입력이 부를 함수(`submit`, `retry`, `changeTitle`)를 hook 이 만들어 돌려준다.
- 거르기, 정렬, 합계 같은 목록 계산은 hook 이 `utils/` 의 함수로 하고 결과만 돌려준다. 값 하나를 꾸미는 표시용
  변환(날짜, 숫자)은 컴포넌트가 부르므로 hook 에 두지 않는다.
- 오류는 `src/lib/error-message.ts` 의 함수로 문장 키를 골라 돌려준다. 문장은 컴포넌트가 `t` 로 그린다.

맞는 모양은 위 「컴포넌트 하나가 그릴 값」의 `usePostList` 다. 아래 두 모양은 쓰지 않는다.

```ts
// 피할 형태 - 컴포넌트의 hook 이 조회 결과를 그대로 돌려준다. 컴포넌트가 isPending, data 를 다시 꺼내 판단해야 한다
export function usePostList() {
  return useGetPosts();
}
```

```ts
// 피할 형태 - 조회 결과와 거기서 꺼낸 값을 함께 돌려준다. 같은 값이 두 이름으로 나간다
export function usePostsWithData() {
  const postsQuery = useGetPosts();
  return { postsQuery: postsQuery, posts: postsQuery.data ?? [] };
}
```

### 그 밖의 React hook

React 공식 문서가 각 hook 의 용도와 피할 쓰임으로 적은 것을 옮겼다.

| hook                   | 쓴다                                                                                                     | 쓰지 않는다                                                                                           | 출처                                                                                  |
|------------------------|----------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| `useLayoutEffect`      | 화면을 칠하기 전에 레이아웃을 재야 할 때(툴팁 위치를 크기에 맞춰 정하기)                                 | 그 밖의 경우. 화면 칠하기를 막아 느려질 수 있으므로 `useEffect` 를 먼저 쓴다                          | [useLayoutEffect][ref-use-layout-effect]                                              |
| `useSyncExternalStore` | React 밖 store 나 브라우저 API(온라인 여부 등)의 값을 구독할 때                                          | React 의 state 로 둘 수 있는 값. 가능하면 `useState`, `useReducer` 를 쓴다                            | [useSyncExternalStore][ref-use-sync-external-store]                                   |
| `useId`                | 접근성 속성(`aria-describedby`, `htmlFor`)을 이을 고유 id                                                | 목록의 `key`. `key` 는 데이터에서 만든다                                                              | [useId][ref-use-id]                                                                   |
| `useTransition`        | 급하지 않은 state 업데이트를 뒤에서 그려 화면이 멈추지 않게 할 때(탭 전환)                               | 입력창의 값. 자기 `set` 함수가 없는 값(props)은 `useDeferredValue` 를 쓴다                            | [useTransition][ref-use-transition]                                                   |
| `useDeferredValue`     | 새 값을 그리는 동안 이전 값을 보여 줄 때(검색 결과)                                                      | 네트워크 요청 줄이기. 요청 횟수는 줄여 주지 않는다                                                    | [useDeferredValue][ref-use-deferred-value]                                            |

## 모르는 것

- 화면. hook 은 JSX 를 돌려주지 않는다. 파일 확장자도 `.ts` 다.
- 컴포넌트가 그리는 문장. hook 은 번역 키를 돌려주고 컴포넌트가 `t` 로 그린다. 토스트 알림만 hook 이 `t` 로 띄운다.
- 다른 기능. 다른 feature 의 hook 을 import 하지 않는다.

## 위아래와 잇는 자리

- 위: 컴포넌트가 hook 을 한 번 부르고 결과를 이름 붙인 변수 하나로 받는다.
- 아래: `api/` 의 조회 옵션과 요청 함수, `utils/` 의 계산 함수를 부른다.

## StrictMode

`StrictMode` 는 개발 모드에서만 아래를 한 번 더 하고, 운영 빌드에는 영향이 없다.

- 컴포넌트 함수, `useState`/`useMemo`/`useReducer` 의 초기화 함수, 상태 갱신 함수를 두 번 부른다.
- 화면에 붙인 직후 effect 를 정리하고 다시 실행한다(붙이기 -> 떼기 -> 붙이기).

출처: [React `StrictMode`][strict]

두 번 돌아 결과가 달라지면 코드가 순수하지 않거나 정리 함수가 빠진 것이다. 원인을 고친다. 두 번째 실행을 막는
표시(`useRef` 로 "이미 돌았다" 기록 등)를 두지 않는다. hook 에서 지킬 것:

- `useState` 초기화 함수와 상태 갱신 함수(`setX((prev) => ...)`)는 순수하게 쓴다. 안에서 요청, 저장, 로그를 하지
  않는다. 두 번 불린다.
  - 출처: [컴포넌트를 순수하게 유지하기][keeping-pure]
- effect 마다 정리 함수가 짝을 이룬다(구독 해제, 타이머 해제, 요청 취소). 붙이기 -> 떼기 -> 붙이기를 거쳐도 결과가
  한 번 붙인 것과 같아야 한다.
  - 출처: [개발 모드에서 Effect 가 두 번 실행될 때][effect-twice]

## 라이브러리는 공식 문서 모양으로 쓴다

라이브러리를 부르는 코드는 그 라이브러리 공식 문서의 예제 모양을 따른다. 문서에 없는 래퍼, 상수, 요청 함수 층을
만들지 않는다. 문서와 다르게 써야 하면 그 이유를 한 줄 주석으로 단다. 예시 코드가 따른 공식 문서는 그 코드나 규칙
문장 가까이의 `출처:` 줄에 있다.

라이브러리는 공식 문서에 나온 API 와 옵션만 쓴다. 라이브러리를 직접 건드리거나 라이브러리가 맡은 일을 밖에서 다시
제어하지 않는다.

- 문서에 없는 내부 속성, 비공개 함수를 읽거나 고치지 않는다.
- `node_modules` 의 소스를 고치거나 patch 하지 않는다.
- 라이브러리가 그린 DOM 이나 라이브러리가 정한 값을 밖에서 다시 바꾸지 않는다(이벤트마다 값을 되돌리기 등).

문서에 없는 동작은 라이브러리가 지켜 주지 않는다. 버전이 바뀌면 경고 없이 깨지고, 그때 그 코드를 누가 책임지고
무엇을 근거로 고칠지 알 수 없다. 공식 문서에 있는 기능으로 안 되면 코드를 쓰기 전에 사용자에게 알린다.

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 새로 고침해도 값이 남아야 한다               | 주소에 두는 hook 을 쓴다                          | 전역 상태에 둔다                               |
| 조회 결과를 컴포넌트가 그린다                | `status` 로 나눈 이름 붙인 타입으로 돌려준다      | 조회 결과를 그대로 돌려준다                    |
| 서버에서 자원 하나를 받는다                  | `use-get-<자원>` 에서 `useQuery` 를 부른다        | 컴포넌트의 hook 마다 `useQuery` 를 부른다      |

## 작업 순서

### 쓰는 순서

1. 위 「hook 을 만드는 때」로 hook 이 필요한지 정한다. 필요 없으면 컴포넌트 안 `useState` 로 끝낸다.
2. 컴포넌트가 그릴 값을 이름 붙인 타입으로 먼저 적는다.
3. 그 타입을 만드는 일(조회, 변경, 계산 호출, 함수)을 hook 에 쓴다.

완료 기준: hook 이 자기보다 아래 폴더(`api/`, `utils/`, `types/`)만 import 한다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
F=src/features
# hook 이 JSX 를 돌려주지 않는지
find $F -path '*/hooks/*.tsx' ! -name '*.test.tsx'
# useQuery 를 use-get-<자원> 밖에서 부르지 않는지
grep -rln 'useQuery(' $F/*/hooks | grep -v '/use-get-[^/]*$'
```

- 두 명령 모두 아무것도 출력하지 않아야 한다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다. 행은 「맡는 일」의 절 순서를 따른다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| 컴포넌트의 hook 이 조회 결과를 그대로 돌려준다                | hook 은 그릴 값을 돌려준다         |
| `use-get-<자원>` 밖의 hook 이 `useQuery` 를 부른다            | 조회는 `use-get-<자원>` 이 받는다  |
| hook 을 조건문, 반복문, 이른 `return` 뒤에서 부른다           | hook 은 맨 위에서만 부른다         |
| hook 을 부르지 않는 함수 이름이 `use` 로 시작한다             | 계산은 `utils/` 의 함수로 둔다     |

[use-search-params]: https://reactrouter.com/api/hooks/useSearchParams
[custom-hooks]: https://react.dev/learn/reusing-logic-with-custom-hooks
[render-hook]: https://testing-library.com/docs/react-testing-library/api#renderhook
[queries]: https://tanstack.com/query/latest/docs/framework/react/guides/queries
[strict]: https://react.dev/reference/react/StrictMode
[ref-use-layout-effect]: https://react.dev/reference/react/useLayoutEffect
[ref-use-sync-external-store]: https://react.dev/reference/react/useSyncExternalStore
[ref-use-id]: https://react.dev/reference/react/useId
[ref-use-transition]: https://react.dev/reference/react/useTransition
[ref-use-deferred-value]: https://react.dev/reference/react/useDeferredValue
[inverse-data-flow]: https://react.dev/learn/thinking-in-react#step-5-add-inverse-data-flow
[server-state]: https://tanstack.com/query/latest/docs/framework/react/guides/does-this-replace-client-state
[share-logic-not-state]: https://react.dev/learn/reusing-logic-with-custom-hooks#custom-hooks-let-you-share-stateful-logic-not-state-itself
[hooks-top-level]: https://react.dev/reference/rules/rules-of-hooks#only-call-hooks-at-the-top-level
[hook-names]: https://react.dev/learn/reusing-logic-with-custom-hooks#hook-names-always-start-with-use
[use-prefix]: https://react.dev/learn/reusing-logic-with-custom-hooks#should-all-functions-called-during-rendering-start-with-the-use-prefix
[query-options]: https://tanstack.com/query/latest/docs/framework/react/guides/query-options
[keeping-pure]: https://react.dev/learn/keeping-components-pure
[effect-twice]: https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development
[hooks-react-functions]: https://react.dev/reference/rules/rules-of-hooks#only-call-hooks-from-react-functions
