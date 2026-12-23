---
name: layer-features-hooks-use-query
description: >-
  기능 폴더의 hook 에서 `useQuery` 를 쓰는 규칙. 조회 결과를 `status` 로 나눈 상태 하나로 바꿔 돌려주는 법, 조회가
  여럿일 때 합치는 법, 불러오는 중과 실패 화면을 그리는 자리를 정한다. 조회 hook 을 쓰거나 고치거나 리뷰할 때
  사용한다. "조회 상태", "isLoading 어디서", "로딩 화면 중복" 요청에도 사용한다.
applies-to: [react-web]
---

# `useQuery`

조회 결과를 hook 이 어떻게 바꿔 컴포넌트에 주는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - `useQuery` 는 `use-get-<자원>` 에서만 부른다.
  - 컴포넌트의 hook 이 조회 결과를 `status` 하나로 바꿔 돌려주고, 컴포넌트는 그 `status` 만 본다.
  - 컴포넌트에 `isPending`, `isLoadingError`, `data ?? []` 를 쓰지 않는다.
  - 서로 기대지 않는 조회는 `useQuery` 를 따로 불러 함께 보낸다.

## 맡는 일

### 조회는 두 단으로 나눈다

| 단 | 파일                      | 하는 일                                                                |
|----|---------------------------|------------------------------------------------------------------------|
| 1  | `hooks/use-get-<자원>.ts` | `useQuery` 를 부르고 조회 결과를 그대로 돌려준다                       |
| 2  | `hooks/use-<컴포넌트>.ts` | 1단의 결과를 `status` 로 나눠 돌려준다. 계산은 `utils/` 의 함수로 한다 |

컴포넌트는 hook 이 돌려준 `status` 를 보고 무엇을 그릴지 고른다.

### 상태는 셋이다

| `status`    | 뜻                           | 함께 오는 값           |
|-------------|------------------------------|------------------------|
| `"pending"` | 처음 불러오는 중             | 없음                   |
| `"error"`   | 한 번도 받지 못하고 실패했다 | 다시 시도 함수 `retry` |
| `"success"` | 그릴 값이 있다               | 그릴 값                |

```ts
// 1단: 받기만 한다
export function useGetPosts(): UseQueryResult<readonly Post[], Error> {
  return useQuery(postsOptions());
}
```

```ts
// 2단: 조회 결과를 status 로 나눈다
export function usePostList(): PostListView {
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
  // 받았다. 여기서부터 postsQuery.data 는 항상 있다
  return { status: "success", posts: postsQuery.data };
}
```

```tsx
// 컴포넌트: status 만 본다
const view: PostListView = usePostList();
if (view.status === "pending") {
  return <QueryLoading />;
}
if (view.status === "error") {
  return <QueryFailed retry={view.retry} />;
}
return <PostTable posts={view.posts} />;
```

```tsx
// 피할 형태 - 컴포넌트가 조회 상태를 직접 가르고, 없는 값을 빈 배열로 메운다
const postsQuery: UseQueryResult<readonly Post[], Error> = useGetPosts();
if (postsQuery.isPending) {
  return <QueryLoading />;
}
const posts: readonly Post[] = postsQuery.data ?? [];
```

- 불러오는 중과 실패 화면은 공용 컴포넌트 하나가 그린다. 컴포넌트마다 같은 화면을 다시 쓰지 않는다.
- 받은 뒤 다시 받기에 실패하면 `"success"` 그대로다. 마지막에 받은 값을 계속 그린다.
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
# 컴포넌트가 조회 상태를 직접 가르지 않는지 (나온 줄은 hook 으로 옮기거나 남기는 이유를 댄다)
grep -rnE 'Query\.(isLoading|isPending|isLoadingError|isError)\b' $F/*/components --include='*.tsx' | grep -v '\.test\.'
```

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| 컴포넌트가 `isLoading`, `isLoadingError` 를 직접 확인한다     | 조회 상태는 hook 이 나눈다         |
| 불러오는 중, 실패 화면을 컴포넌트마다 다시 썼다               | 공용 컴포넌트 하나가 그린다        |

[tanstack-typescript]: https://tanstack.com/query/latest/docs/framework/react/typescript
[parallel-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries
[dependent-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/dependent-queries
[query-callbacks-removed]: https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5#callbacks-on-usequery-and-queryobserver-have-been-removed
