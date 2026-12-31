---
name: layer-features-hooks-use-query
description: >-
  기능 폴더의 컴포넌트와 hook 에서 `useQuery` 를 쓰는 규칙. `useQuery` 를 부르는 자리, 조회가 여럿이거나 계산이 있을 때
  `status` 하나로 바꿔 돌려주는 법, 불러오는 중과 실패 화면을 그리는 자리를 정한다. 조회를 쓰거나 고치거나 리뷰할 때
  사용한다. "조회 상태", "isLoading 어디서", "로딩 화면 중복" 요청에도 사용한다.
applies-to: [react-web]
---

# `useQuery`

`useQuery` 를 어디에서 부르고, 조회 결과를 어떻게 그리는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - `useQuery` 는 값을 쓰는 곳에서 `api/` 의 조회 옵션을 넘겨 부른다.
  - 조회 하나를 그대로 그리면 컴포넌트가 부르고, `isPending`, `isLoadingError` 로 가른다.
  - 조회 여럿을 합치거나 목록을 계산하면 컴포넌트의 hook 이 부르고, 결과를 `status` 하나로 바꿔 돌려준다.
  - `data ?? []` 로 메우지 않는다. 불러오는 중과 실패가 "없음" 으로 보인다.
  - 서로 기대지 않는 조회는 `useQuery` 를 따로 불러 함께 보낸다.

## 맡는 일

### 부르는 자리

| 하는 일                                                   | `useQuery` 를 부르는 곳   |
|-----------------------------------------------------------|---------------------------|
| 조회 하나를 그대로 그린다                                 | 컴포넌트                  |
| 조회 여럿을 합치거나 목록을 계산한다                      | 컴포넌트의 hook           |
| 다른 hook 의 값이 드는 조회 처리를 두 곳 이상이 함께 쓴다 | `hooks/use-get-<자원>.ts` |

같은 조회 옵션은 조회 키가 같으므로, 여러 곳에서 불러도 캐시 하나를 함께 쓴다. 캐시를 함께 쓰려고 hook 을 만들지
않는다.

```tsx
// 조회 하나를 그대로 그린다: 컴포넌트가 바로 부른다
export function PostList(): JSX.Element {
  const postsQuery: UseQueryResult<readonly Post[], Error> = useQuery(postsOptions());

  function retry(): void {
    void postsQuery.refetch();
  }

  // 아직 받는 중이다
  if (postsQuery.isPending) {
    return <QueryLoading />;
  }
  // 한 번도 받지 못하고 실패했다
  if (postsQuery.isLoadingError) {
    return <QueryFailed retry={retry} />;
  }
  // 받았다. 여기서부터 postsQuery.data 는 항상 있다
  return (
    <>
      {postsQuery.isRefetchError ? <RefetchFailed /> : <></>}
      <PostTable posts={postsQuery.data} />
    </>
  );
}
```

### 상태는 셋이다

컴포넌트가 조회를 바로 부르든 hook 이 바꿔 돌려주든 세 상태를 모두 그린다. hook 이 돌려줄 때의 모양은 이렇다.

| `status`    | 뜻                           | 함께 오는 값                    |
|-------------|------------------------------|---------------------------------|
| `"pending"` | 처음 불러오는 중             | 없음                            |
| `"error"`   | 한 번도 받지 못하고 실패했다 | 다시 시도 함수 `retry`          |
| `"success"` | 그릴 값이 있다               | 그릴 값, 다시 받기에 실패했는지 |

```ts
// 목록을 계산한다: hook 이 조회 결과를 status 로 나누고 거른 목록을 돌려준다
export function usePostList(keyword: string): PostListView {
  const postsQuery: UseQueryResult<readonly Post[], Error> = useQuery(postsOptions());

  function retry(): void {
    void postsQuery.refetch();
  }

  if (postsQuery.isPending) {
    return { status: "pending" };
  }
  if (postsQuery.isLoadingError) {
    return { status: "error", retry: retry };
  }
  const posts: readonly Post[] = filterPosts(postsQuery.data, keyword);
  return { status: "success", posts: posts, isRefetchFailed: postsQuery.isRefetchError };
}
```

```tsx
// 컴포넌트: hook 이 준 status 만 본다
const view: PostListView = usePostList(keyword);
if (view.status === "pending") {
  return <QueryLoading />;
}
if (view.status === "error") {
  return <QueryFailed retry={view.retry} />;
}
return (
  <>
    {view.isRefetchFailed ? <RefetchFailed /> : <></>}
    <PostTable posts={view.posts} />
  </>
);
```

```tsx
// 피할 형태 - 없는 값을 빈 배열로 메운다. 받지 못한 것과 글이 없는 것이 똑같이 보인다
const postsQuery: UseQueryResult<readonly Post[], Error> = useQuery(postsOptions());
const posts: readonly Post[] = postsQuery.data ?? [];
```

- 불러오는 중과 실패 화면은 공용 컴포넌트 하나가 그린다. 컴포넌트마다 같은 화면을 다시 쓰지 않는다.
- 받은 뒤 다시 받기에 실패하면 `"success"` 그대로다. 마지막에 받은 값을 계속 그린다.
  컴포넌트가 바로 부르면 `isRefetchError` 를 보고 작은 경고를 함께 그린다. hook 이 돌려주면 그 값도 함께 준다. 경고가
  없으면 사용자는 오래된 값을 새 값으로 안다.
- 보조 조회(이름 목록, 기준값)는 상태 판정에 넣지 않는다. 없으면 기본값으로 그린다.
- `useQuery` 에는 `onSuccess`, `onError` 콜백이 없다. 조회 결과에 따른 일은 돌려받은 상태를 보고 한다.
  - 출처: [TanStack Query v5: `useQuery` 의 콜백이 없어졌다][query-callbacks-removed]

### 조회가 여럿일 때

- 조회 여럿을 한 hook 에서 합칠 때는 조회마다 `isPending`, `isLoadingError` 를 확인해 먼저 돌려준다. 그 아래
  줄부터는 타입이 `data` 를 있는 값으로 본다.
- `isLoading` 으로는 `data` 가 좁혀지지 않는다. `data` 를 빈 값으로 메워 상태를 가리지 않는다.
  - 출처: [TanStack Query TypeScript: 타입 좁히기][tanstack-typescript]
- 서로 기대지 않는 조회는 `useQuery` 를 따로 부르면 함께 나간다. 앞 조회의 결과가 꼭 필요할 때만 `enabled` 로
  기다리게 한다. 그렇지 않은데 기다리게 하면 요청이 차례로 이어져 느려진다.
  - 출처: [TanStack Query Parallel Queries][parallel-queries], [TanStack Query Dependent Queries][dependent-queries]

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 불러오는 중, 실패 화면을 그린다              | 공용 컴포넌트 하나에 상태를 넘긴다                | 컴포넌트마다 같은 화면을 다시 쓴다             |
| 서로 기대지 않는 조회가 여럿이다             | `useQuery` 를 따로 불러 함께 보낸다               | `enabled` 로 앞 조회를 기다리게 한다           |

## 끝내기 전 검사

```bash
F=src/features
# 조회 결과를 빈 값으로 메우지 않는지 (나온 줄은 세 상태로 가르거나, 보조 조회인지 본다)
grep -rnE '\.data \?\? ' $F/*/components $F/*/hooks | grep -v '\.test\.'
```

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                               | 어긋나는 규칙                        |
|----------------------------------------------------|--------------------------------------|
| `data ?? []` 로 불러오는 중과 실패를 메운다        | 세 상태를 먼저 가른다                |
| 조회 하나를 상태 이름만 바꿔 돌려주는 hook 이 있다 | 그대로 그리면 컴포넌트가 바로 부른다 |
| 불러오는 중, 실패 화면을 컴포넌트마다 다시 썼다    | 공용 컴포넌트 하나가 그린다          |

[tanstack-typescript]: https://tanstack.com/query/latest/docs/framework/react/typescript
[parallel-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries
[dependent-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/dependent-queries
[query-callbacks-removed]: https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5#callbacks-on-usequery-and-queryobserver-have-been-removed
