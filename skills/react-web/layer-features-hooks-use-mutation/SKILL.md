---
name: layer-features-hooks-use-mutation
description: >-
  기능 폴더의 hook 과 버튼에서 `useMutation` 을 쓰는 규칙. 변경을 `mutate()` 로 부르는 법, 목록 다시 받기와 성공/실패 알림을
  hook 의 `onSuccess`/`onError` 에 두는 법, `mutateAsync` 를 쓰는 때를 정한다. 변경 hook 을 쓰거나 고치거나 리뷰할 때
  사용한다. "useMutation", "mutateAsync", "성공 토스트 어디에" 요청에도 사용한다.
applies-to: [react-web]
---

# `useMutation`

변경 hook 이 `useMutation` 을 어떻게 부르는지 정한다.

## 한눈에

- 꼭 지킬 것:
  - 변경은 `mutate()` 로 부른다. 목록 다시 받기와 성공/실패 알림은 hook 의 `onSuccess`/`onError` 가, 창 닫기는 부르는
    쪽이 `mutate()` 에 넘긴 `onSuccess` 가 맡는다.
  - 변경 뒤 처리한 대상은 상태에 따로 담지 않고 `mutate()` 에 넘긴 값으로 받는다.

## 맡는 일

### 변경 hook

변경은 `mutate(값, { onSuccess })` 로 부른다. 끝난 뒤 하는 일은 두 곳에 나눠 둔다.
버튼 하나만 쓰는 변경은 hook 파일을 만들지 않고 버튼 안에서 `useMutation` 을 불러도 된다. 나눠 두는 법은 같다.

| 하는 일                                 | 두는 곳                                       | 컴포넌트가 사라지면 |
|-----------------------------------------|-----------------------------------------------|---------------------|
| 목록 다시 받기, 성공 알림, 실패 알림    | hook 의 `useMutation({ onSuccess, onError })` | 그래도 돈다         |
| 창 닫기, 편집 끝내기처럼 그 화면만의 일 | 부르는 쪽이 `mutate()` 에 넘기는 `onSuccess`  | 돌지 않는다         |

알림을 부르는 쪽에 두면 요청 중에 창이 닫혔을 때 알림이 뜨지 않는다. 그래서 알림은 hook 에 둔다.

출처: [TanStack Query Mutations][mutations]

```ts
// hook 안: 목록 다시 받기와 알림
function requestDelete(post: Post): Promise<void> {
  return deletePost(post.id);
}

// 두 번째 인자 post 는 mutate() 에 넘긴 값이다
async function handleSuccess(_result: void, post: Post): Promise<void> {
  await queryClient.invalidateQueries({ queryKey: postsOptions().queryKey });
  toast.success(t("toast.postDeleteSuccess", { title: post.title }));
}

function handleError(error: Error): void {
  showErrorToast(error, t("toast.postDeleteFailure"));
}

const remove: UseMutationResult<void, Error, Post> = useMutation({
  mutationFn: requestDelete,
  onSuccess: handleSuccess,
  onError: handleError,
});
```

```tsx
// 컴포넌트 안: 그 화면만의 일
function closeConfirm(): void {
  setIsConfirmOpen(false);
}

remove.mutate(post, { onSuccess: closeConfirm });
```

그 밖에 지킬 것:

- 변경 뒤 어느 조회를 다시 받을지는 hook 의 `onSuccess` 가 정한다. 무효화할 키는 `api/` 의 조회 옵션에서
  꺼낸다(`postsOptions().queryKey`).
  - 출처: [TanStack Query 변경 뒤 무효화][invalidations-from-mutations], [TanStack Query Query Options][query-options]
- 변경이 끝난 뒤 처리한 대상이 필요하면 상태에 따로 담지 않는다. `mutate()` 에 넘긴 값이 `onSuccess` 의 두 번째
  인자로 돌아온다.
- 성공 문장이 다른 변경(이름 바꾸기, 덮어쓰기)은 `useMutation` 을 따로 둔다. 하나로 묶으면 hook 이 어느 문장을
  띄울지 알 수 없다.
- 실패 알림은 `onError` 가 띄운다. `ApiError` 가 아닌 오류는 `console.error` 로 남긴다. hook 이 오류를 잡고 아무것도
  알리지 않으면 실패해도 성공처럼 보인다.
- `mutateAsync` 와 `try`/`catch` 는 결과에 따라 다음 일이 갈릴 때만 쓴다. `mutateAsync` 는 오류를 던지므로 부른 곳이
  잡는다.
- 한 자원의 조회와 변경(목록, 만들기, 고치기, 지우기)을 묶은 hook 은 "하는 일이 많다" 는 이유로 나누지 않는다.
  고칠 이유는 그 자원의 API 하나뿐이다. 조회는 그 hook 이 `useQuery(xxxOptions())` 로 받는다.

```ts
// 피할 형태 - 지울 글을 상태에 따로 담는다. 같은 값이 상태와 mutate 인자 두 곳에 있다
const [deletingPost, setDeletingPost] = useState<Post | null>(null);

function handleSuccess(): void {
  notifyDeleted(deletingPost?.title ?? "");
}
```

## 판단 기준

| 상황                                         | 이렇게 한다                                       | 이렇게 하지 않는다                             |
|----------------------------------------------|---------------------------------------------------|------------------------------------------------|
| 변경 뒤 처리한 대상이 필요하다               | `onSuccess` 의 두 번째 인자로 받는다              | 대상을 상태에 따로 담는다                      |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                      |
|---------------------------------------------------------------|------------------------------------|
| 변경 hook 안에서 오류를 잡고 아무것도 알리지 않는다           | 실패 알림은 `onError` 가 띄운다    |
| `mutateAsync` 를 `try`/`catch` 로 감싸 알림만 띄운다          | 변경은 `mutate()` 로 부른다        |
| 성공 알림을 `mutate()` 에 넘긴 `onSuccess` 에서 띄운다        | 알림은 hook 의 `onSuccess` 에 둔다 |
| 변경 뒤 처리할 대상을 상태에 담는다                           | 대상은 `mutate()` 인자로 받는다    |

[mutations]: https://tanstack.com/query/latest/docs/framework/react/guides/mutations
[query-options]: https://tanstack.com/query/latest/docs/framework/react/guides/query-options
[invalidations-from-mutations]: https://tanstack.com/query/latest/docs/framework/react/guides/invalidations-from-mutations
