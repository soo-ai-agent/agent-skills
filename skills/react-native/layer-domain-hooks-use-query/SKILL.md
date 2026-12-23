---
name: layer-domain-hooks-use-query
description: >-
  React Native 앱의 훅에서 `useQuery` 를 쓰는 규칙.
  조회 훅 하나가 `useQuery` 를 부르고 결과를 그릴 값과 상태 enum 으로 바꿔 돌려주는 법, queryKey, 조회를 끄는 법, 취소를 정한다.
  조회 훅을 쓰거나 고치거나 리뷰할 때 사용한다.
  "조회 훅", "조회 상태", "isLoading 어디서", "queryKey", "검색어가 바뀌면 다시 조회" 요청에도 사용한다.
applies-to: [react-native]
---

# `useQuery`

조회 결과를 훅이 어떻게 바꿔 화면에 주는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-api** - 요청 함수와 변환, **ts-api** - 조회 결과의 타입

## 한눈에

- 꼭 지킬 것:
  - `useQuery` 는 훅 안에서만 부르고, 화면과 컴포넌트에서는 부르지 않는다.
  - 조회 하나에 훅 하나를 둔다.
  - queryKey 는 그 훅에 적고, 조회 함수가 쓰는 값 가운데 바뀌는 값을 모두 담는다.
  - 조회 함수는 `services` 나 `api` 의 함수를 부르고, 받은 `signal` 을 넘긴다.
  - 훅은 조회 결과를 그릴 값과 상태로 바꿔 돌려주고, 화면이 `isPending`, `data ?? []` 를 다루지 않게 한다.

## 맡는 일

### 조회 훅

```ts
export function usePlaceSearch(trimmedKeyword: string): PlaceSearch {
  const { data, isFetching, isError, error, refetch }: UseQueryResult<Place[], Error> = useQuery({
    queryKey: ["places", trimmedKeyword],
    queryFn: ({ signal }: QueryFunctionContext) => findPlaceList(trimmedKeyword, signal),
    enabled: canSearchKeyword(trimmedKeyword),
  });

  const results: Place[] = data ?? [];
  const isSearchDown: boolean = error instanceof PlaceSearchDownError;
  const searchStatus: PlaceSearchStatus = getPlaceSearchStatus({
    resultCount: results.length,
    isSearching: isFetching,
    hasSearchFailed: isError,
    isSearchDown,
  });

  const tryAgain = (): void => {
    void refetch();
  };

  return { results, searchStatus, tryAgain };
}
```

- `useQuery` 결과를 구조 분해할 때 `UseQueryResult<데이터 타입, Error>` 를 적는다.
- `data` 가 오기 전의 기본값(빈 배열)은 훅이 채운다.
- 불러오는 중, 실패, 빈 결과, 결과 있음을 가르는 판단은 `services` 의 함수가 하고, 훅은 상태 enum 을 돌려준다.
- 오류의 종류는 `instanceof` 로 가르고, 오류 객체를 화면에 넘기지 않는다.
- 다시 시도 함수는 `refetch` 를 감싸 훅이 돌려준다.
- 받은 뒤 다시 받기에 실패해도 마지막에 받은 값이 있으면 그 값을 계속 그린다.
- `useQuery` 에는 `onSuccess`, `onError` 콜백이 없으므로, 결과에 따른 일은 돌려받은 상태를 보고 한다.

출처:

- [TanStack Query Queries][queries]
- [TanStack Query v5 에서 없어진 콜백][query-callbacks-removed]

### queryKey 와 조회 함수

- queryKey 의 첫 값은 자원의 이름이고, 그 뒤에 조회를 정하는 값을 적는다.
- 조회 함수가 쓰는 값이 queryKey 에 빠지면, 그 값이 바뀌어도 옛 결과가 그대로 보인다.
- 조회 함수는 받은 `signal` 을 요청 함수까지 넘겨, 필요 없어진 요청이 취소되게 한다.
- 조회 함수는 오류를 잡지 않고 던진다.

출처:

- [TanStack Query 조회 키][query-keys]
- [TanStack Query 조회 취소][query-cancellation]

### 조회를 끄는 때

- 조건이 맞을 때만 조회하려면 `enabled` 에 `services` 의 판단 함수 결과를 넘긴다.
- 조회에 필요한 값이 아직 없어 조회 함수를 만들 수 없으면 `skipToken` 을 쓴다.
- `skipToken` 을 쓴 조회는 `refetch` 로 다시 받을 수 없다.
- 서로 기대지 않는 조회는 `useQuery` 를 따로 부르면 함께 나간다.
- 앞 조회의 결과가 꼭 필요할 때만 뒤 조회를 기다리게 한다.

출처:

- [TanStack Query 조회 끄기][query-disabling]
- [TanStack Query 함께 보내는 조회][parallel-queries]
- [TanStack Query 앞 조회를 기다리는 조회][dependent-queries]

```tsx
// 피할 형태 - 화면이 조회 상태를 직접 가르고, 없는 값을 빈 배열로 메운다
const placesQuery: UseQueryResult<Place[], Error> = useQuery({ queryKey: ["places"], queryFn: findPlaces });
if (placesQuery.isPending) {
  return <ActivityIndicator />;
}
const places: Place[] = placesQuery.data ?? [];
```

## 판단 기준

| 상황                                     | 이렇게 한다                                    | 이렇게 하지 않는다                   |
|------------------------------------------|------------------------------------------------|--------------------------------------|
| 화면이 조회 결과를 그린다                | 훅이 그릴 값과 상태 enum 으로 바꿔 준다        | 조회 결과를 그대로 화면에 넘긴다     |
| 조회가 값에 따라 달라진다                | 그 값을 queryKey 에 담는다                     | queryKey 를 고정해 둔다              |
| 입력이 멈춘 뒤에 조회한다                | 훅이 늦춘 값을 queryKey 에 담는다              | 입력할 때마다 요청한다               |
| 조건이 맞지 않으면 조회하지 않는다       | `enabled` 나 `skipToken` 을 쓴다               | 조회 함수 안에서 빈 값을 돌려준다    |
| 서버가 못 쓰는 상태와 일반 실패가 다르다 | 요청 파일의 오류 클래스를 `instanceof` 로 본다 | 상태 코드를 화면까지 올린다          |
| 같은 조회를 두 훅이 쓰게 됐다            | 사용자에게 알리고 조회 훅을 나눌지 정한다      | 두 훅에 같은 queryKey 를 따로 적는다 |

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
[ -d src ] || { echo "실패: src 가 없어 검사하지 못했다"; exit 1; }
failed=0
outside=$(grep -rnE '(^|[^A-Za-z_.])use(Query|Queries|InfiniteQuery)[(<]' src --include='*.ts' --include='*.tsx' \
  | grep -vE '^src/[A-Za-z]+/hooks/')
if [ -n "$outside" ]; then
  echo "들어 있다: 훅 밖에서 useQuery 를 부른다"
  echo "$outside"
  failed=1
fi
upper=$(grep -rnE '\.(isLoading|isPending|isFetching|isLoadingError)\b' src/*/screens src/*/components \
  --include='*.tsx' 2>/dev/null)
if [ -n "$upper" ]; then
  echo "들어 있다: 화면이나 컴포넌트가 조회 상태를 직접 가른다"
  echo "$upper"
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

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                  | 어긋나는 규칙                         |
|-------------------------------------------------------|---------------------------------------|
| 화면이나 컴포넌트가 `useQuery` 를 부른다              | 조회는 훅이 한다                      |
| 화면이 `isPending`, `isError`, `data ?? []` 를 다룬다 | 훅이 그릴 값과 상태로 바꿔 준다       |
| queryKey 에 조회 함수가 쓰는 값이 빠져 있다           | 바뀌는 값을 모두 담는다               |
| 조회 함수가 `signal` 을 넘기지 않는다                 | 필요 없어진 요청은 취소되게 한다      |
| 조회 함수가 오류를 잡아 빈 값을 돌려준다              | 조회 함수는 오류를 던진다             |
| 훅이 조회 결과와 거기서 꺼낸 값을 함께 돌려준다       | 같은 값을 두 이름으로 내보내지 않는다 |
| 훅이 오류 객체나 상태 코드를 돌려준다                 | 상태 enum 이나 문구로 바꿔 돌려준다   |

[queries]: https://tanstack.com/query/latest/docs/framework/react/guides/queries
[query-callbacks-removed]: https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5#callbacks-on-usequery-and-queryobserver-have-been-removed
[query-keys]: https://tanstack.com/query/latest/docs/framework/react/guides/query-keys
[query-cancellation]: https://tanstack.com/query/latest/docs/framework/react/guides/query-cancellation
[query-disabling]: https://tanstack.com/query/latest/docs/framework/react/guides/disabling-queries
[parallel-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/parallel-queries
[dependent-queries]: https://tanstack.com/query/latest/docs/framework/react/guides/dependent-queries
