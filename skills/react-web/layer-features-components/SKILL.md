---
name: layer-features-components
description: >-
  기능 폴더의 컴포넌트(`src/features/<기능>/components/`) 작성 규칙. 조회 하나는 컴포넌트가 바로 부르고
  조회 여럿 합치기, 변경, 목록 계산은 hook 으로 빼는 기준, 안쪽 조각을 두는 자리, 불러오는 중과 실패를 그리는 법, 기능 테스트를 정한다. 기능 화면 조각과 테스트를
  쓰거나 고치거나 리뷰할 때 사용한다. "컴포넌트 추가", "화면이 비어 있다", "테스트 추가" 요청에도 사용한다.
applies-to: [react-web]
---

# 컴포넌트

기능 하나의 화면 조각을 그린다.  
목록, 상세, 버튼과 창처럼 사용자가 보고 누르는 것을 맡는다.  
조회 하나를 그대로 그리면 컴포넌트가 바로 조회한다.  
조회 여럿을 합치거나 목록을 계산해서 얻는 값은 `hooks/` 의 hook 이 만든다.

features 계층(`src/features/<기능>/`)의 한 부분이다.  
업무 기능 하나에 속한 코드를 한 폴더에 모은다.  
import 흐름 `공용 코드 -> features -> app` 의 가운데다.  
feature 는 공용 코드만 import 하고, 다른 feature 와 app 은 import 하지 않는다.  
두 feature 가 한 화면에 필요하면 라우트 화면이 둘을 조립한다.

## 한눈에

- 맡는 파일: `src/features/<기능>/components/` 의 컴포넌트와 그 테스트
- 하는 일: 조회한 값이나 hook 이 준 값으로 목록, 상세, 버튼과 창을 그린다.  
  불러오는 중과 실패도 컴포넌트가 직접 그린다.
- 꼭 지킬 것:
  - 조회 하나를 그대로 그리면 컴포넌트에서 `useQuery(xxxOptions())` 를 바로 부른다.
  - 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기는 `hooks/` 의 자기 hook 에 둔다.
  - 목록, 상세처럼 따로 떼어 쓰는 조각은 자기 데이터를 직접 받는다.  
    라우트 화면이 받아 props 로 나눠 주지 않는다.
  - 한 곳에서만 쓰는 안쪽 조각(목록 한 줄, 버튼 하나)은 같은 파일에 두고 내보내지 않는다.
  - 그 컴포넌트만 쓰는 열림, 펼침 상태는 컴포넌트 안 `useState` 에 둔다.  
    이것 때문에 hook 을 만들지 않는다.
  - 화면의 문장은 번역 키로 적는다.  
    오류 객체의 `message` 를 그리지 않는다.

## feature 폴더

```text
src/features/<기능>/
├─ api/          자원 하나에 파일 하나. 조회 옵션(queryOptions)과 변경 요청 함수
├─ components/   이 기능의 화면 조각. 목록, 상세, 버튼과 창
├─ hooks/        조회 여럿을 합치거나, 목록을 계산하거나, 서버 값을 바꾸는 hook
├─ utils/        이 기능의 계산. React 를 모르는 순수 함수
└─ types.ts      이 기능의 여러 파일이 함께 쓰는 타입
```

필요한 폴더만 만든다.  
`index.ts` 로 다시 내보내지 않고 파일을 직접 import 한다.

```text
라우트 화면 -> components -> hooks -> api/ -> 공용 코드의 HTTP 창구
                   |           |
                   |           +-> utils/, types.ts
                   +-> api/ 의 조회 옵션, utils/, types.ts
```

- 값은 위에서 아래로 props 로 내려가고, 사건은 콜백으로 위로 올라간다.  
  아래 폴더는 위 폴더를 import 하지 않는다.
- 서버 데이터는 서버 캐시 하나에만 둔다.  
  화면 상태에 복사하지 않는다.
- 목록, 상세처럼 따로 떼어 쓰는 조각은 자기 데이터를 직접 받는다.  
  라우트 화면이 한 번에 받아 나눠 주지 않는다.  
  그 안의 표, 줄, 카드는 조각이 받은 값을 props 로 받아 그린다.
- 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기는 hook 과 `utils/` 로 뺀다.  
  그대로 그리는 조회 하나, 그 컴포넌트만 쓰는 화면 상태(`useState`), 값 하나를 표시용으로 바꾸는 `utils/` 호출은
  컴포넌트 안에 둔다.

폴더를 고르는 순서:

1. 화면에 그리는 JSX 면 컴포넌트.
2. 조회 여럿을 합치거나, 목록을 계산하거나, 서버 값을 바꾸거나, 주소에 둔 값을 두 컴포넌트가 함께 쓰면 hook.
3. 서버 요청, 조회 옵션, React 를 모르는 계산, 타입이면 요청, 타입, 계산.

두 폴더에 걸치면 아래 폴더(3 -> 2 -> 1 순서로 아래다)에 둔다.  
아래에 두면 위 폴더가 그것을 쓸 수 있지만, 반대는 import 방향을 깬다.  
쓰는 순서도 아래 폴더부터다: `types.ts` -> `api/` -> `utils/` -> `hooks/` -> `components/`, 화면 배치는 라우트 화면이 한다.

## 역할별로 두는 코드

컴포넌트 파일에는 화면에 그리는 코드, 그대로 그리는 조회 하나, 그 컴포넌트만 쓰는 화면 상태를 둔다.  
조회 여럿 합치기, 목록 계산, 서버 값 바꾸기는 다른 파일로 뺀다.  
그리는 모양과 이런 로직은 바뀌는 때가 달라서, 떼어 두면 한쪽을 고칠 때 다른 쪽을 읽지 않아도 된다.  
떼어 낼 로직이 없으면 파일을 나누지 않는다.  
두 파일을 오가며 읽게 될 뿐이다.

| 파일                      | 두는 것                                                                                                                                              | 두지 않는 것                         |
|---------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------|
| `components/<이름>.tsx`   | props, 그대로 그리는 조회 하나, 그 컴포넌트만 쓰는 `useState`(열림, 펼침), `useTranslation`, `useNavigate`, hook 호출, 값 하나 표시용 변환 호출, JSX | 아래 「컴포넌트에 쓰지 않는 코드」   |
| `hooks/use-<컴포넌트>.ts` | 조회 여럿 합치기, `useMutation`, `useQueryClient`, 목록 계산 호출, 오류의 문장 키 고르기                                                             | JSX                                  |
| `hooks/use-get-<자원>.ts` | 다른 hook 의 값이 들고 두 곳 이상이 함께 쓰는 조회 처리                                                                                              | 조회 옵션을 넘기기만 하는 `useQuery` |
| `utils/<이름>.ts`         | 거르기, 정렬, 합계, 표시용 변환 같은 계산                                                                                                            | React                                |
| `api/<자원>.ts`           | 서버 요청 함수, 조회 옵션                                                                                                                            | 화면 상태                            |

컴포넌트에 쓰지 않는 코드:

- 조회 여럿 합치기.  
  hook 이 결과를 `status` 하나로 바꿔 돌려준다.  
  컴포넌트가 조회마다 상태를 맞춰 보지 않아도 된다.
- 서버 값 바꾸기.  
  `useMutation`, `useQueryClient` 는 hook 에서 부른다.  
  버튼 하나만 쓰는 변경은 버튼 안에서 `useMutation`, `useQueryClient` 를 불러도 된다.  
  이때도 목록 다시 받기와 성공/실패 알림을 `useMutation` 의 `onSuccess`, `onError` 에 둔다.
- 두 컴포넌트가 함께 쓰는 주소의 값.  
  `useSearchParams` 를 쓰는 hook 하나에 모은다.
- 목록 계산.  
  거르기, 정렬, 합계, 묶기, 상위 N개 고르기.  
  hook 이 계산해서 그릴 목록만 돌려준다.
- 오류를 문장 키로 바꾸기.  
  hook 이 문장 키를 돌려준다.
- 요청 함수를 바로 부르기.  
  `onClick` 이나 effect 에서 `api/` 의 요청 함수를 부르지 않는다.

컴포넌트에서 불러도 되는 계산: 값 하나를 표시용으로 바꾸는 `utils/` 함수(날짜, 숫자, 바이트 꾸미기).  
이것 하나 때문에 hook 을 만들지 않는다.

```tsx
// 목록 한 줄을 그리는 PostListItem 안: 값 하나를 꾸미는 함수는 컴포넌트가 바로 부른다
<time dateTime={post.createdAt}>{formatDate(post.createdAt)}</time>
```

hook 은 「컴포넌트에 쓰지 않는 코드」가 있는 컴포넌트에만 둔다.  
이름은 `hooks/use-<컴포넌트 파일 이름>.ts` 다.  
열림 상태 하나처럼 그 컴포넌트만 쓰는 화면 상태는 hook 으로 빼지 않는다.  
한 곳만 쓰는 작은 파일이 늘기 때문이다.

## 맡는 파일

### `src/features/<기능>/components/<이름>`

이 기능의 화면 조각이다.  
파일 하나는 컴포넌트 하나를 내보낸다.  
한 곳에서만 쓰는 안쪽 조각(목록 한 줄, 카드, 버튼 하나, 창 안 내용)은 같은 파일 아래쪽에 두고 내보내지 않는다.  
함께 읽고 함께 고치는 코드라서다.  
다른 파일도 쓰거나, 자기 조회가 있거나, 창이면 파일로 뺀다.  
따로 고치고 따로 테스트하는 코드라서다.

한 화면 조각에만 쓰는 파일이 여럿이면 그 조각 이름의 하위 폴더에 넣는다.  
여러 조각이 함께 쓰는 파일은 `components/` 바로 아래에 둔다.

```text
components/
├─ post-list/        목록에만 쓰는 파일: post-list.tsx, post-list.module.css, post-list.test.tsx
├─ post-detail/      상세에만 쓰는 파일: post-detail.tsx, post-detail.module.css
└─ author-name.tsx   목록과 상세가 함께 쓴다
```

출처: [TanStack Query Queries][queries]

```tsx
// 피할 형태 - 컴포넌트가 조회하고 거른다. 목록 모양을 고칠 때도 조회와 거르기 코드를 함께 읽어야 한다
export function PostList(): JSX.Element {
  const postsQuery = useQuery(postsOptions());
  const shownPosts: readonly Post[] = filterPosts(postsQuery.data, keyword);
  ...
}
```

```tsx
// 이렇게 쓴다 - hooks/use-post-list.ts 가 조회 상태를 나누고 거른 목록을 돌려준다
export type PostListView =
  | { readonly status: "pending" }
  | { readonly status: "error"; readonly retry: () => void }
  | { readonly status: "success"; readonly posts: readonly Post[]; readonly isRefetchFailed: boolean };

export function usePostList(): PostListView {
  const filter: PostFilter = usePostFilter();
  const postsQuery: UseQueryResult<readonly Post[], Error> = useQuery(postsOptions());
  if (postsQuery.isPending) {
    return { status: "pending" };
  }
  if (postsQuery.isLoadingError) {
    return { status: "error", retry: () => postsQuery.refetch() };
  }
  const posts: readonly Post[] = filterPosts(postsQuery.data, filter.keyword);
  return { status: "success", posts: posts, isRefetchFailed: postsQuery.isRefetchError };
}

// components/post-list.tsx 는 hook 이 준 status 로 그릴 것만 고른다
export function PostList(): JSX.Element {
  const list: PostListView = usePostList();
  if (list.status === "pending") {
    return <QueryLoading />;
  }
  ...
}
```

```tsx
// 피할 형태 - 부모가 목록을 받아 자식에게 나눠 준다. 자식이 쓰는 데이터가 바뀔 때마다 부모도 고쳐야 한다
const posts: PostListView = usePostList();
return <PostList posts={posts} />;

// 이렇게 쓴다 - 자식이 직접 받는다. 부모는 id 같은 구분 값만 넘긴다
<PostList />
<PostDetail postId={postId} />
```

## 맡는 일

- 조회 하나를 그대로 그리는 컴포넌트는 `useQuery(xxxOptions())` 를 바로 부르고 `isPending`, `isLoadingError` 로 가른다.
- 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기가 있는 컴포넌트는 `hooks/` 의 자기 hook 을 한 번 부르고 받은 값을 그린다.
- 그 컴포넌트만 쓰는 화면 상태(열림, 펼침)는 컴포넌트 안 `useState` 에 둔다.
- 따로 떼어 쓰는 조각은 자기 데이터를 직접 받는다.  
  같은 조회 옵션은 조회 키가 같으므로, 여러 조각이 불러도 요청과 캐시는 하나다.  
  그 안의 표, 줄, 카드는 조각이 받은 값을 props 로 받아 그리기만 한다.  
  창에서는 열렸을 때만 그리는 창 안 내용이 데이터를 받는다.
- 불러오는 중과 실패는 그 데이터를 쓰는 컴포넌트가 직접 그린다.  
  무엇을 그릴지는 조회 상태나 hook 이 돌려준 `status` 로 고른다.
- 첫 조회가 실패하면 컴포넌트는 실패 문장과 다시 시도 버튼을 그린다.  
  버튼은 `refetch` 나 hook 이 준 `retry` 를 부른다.
- 목록의 한 줄이 몇 줄을 넘으면 이름 붙인 컴포넌트로 뺀다.
- JSX 의 `map` 안에 `map` 을 다시 쓰지 않는다.  
  안쪽 목록은 이름 붙인 컴포넌트로 빼고, 바깥 `map` 은 그 컴포넌트 한 줄만 그린다.  
  그 컴포넌트를 한 곳에서만 쓰면 같은 파일에 둔다.  
  `map` 이 겹치면 닫는 괄호만으로 어느 단계인지 읽을 수 없다.  
  단계마다 보일 것은 hook 이 묶어서 돌려준다. 예시는 아래 「겹친 목록」에 있다.
- 거르기, 정렬, 합계 같은 목록 계산은 hook 이 `utils/` 의 함수로 계산해 돌려준다.  
  값 하나를 꾸미는 표시용 변환만 컴포넌트가 `utils/` 함수로 부른다.
- 사용자에게 보이는 문장은 번역 키로 적는다.
- 이미 받아 둔 값이 있고 다시 받기만 실패하면, 컴포넌트는 마지막 값을 그대로 그리고 작은 경고 표시를 얹는다.  
  실패 화면으로 바꾸지 않는다.  
  경고는 아이콘만 두지 않고 화면 읽기 프로그램이 읽을 글자도 함께 둔다.
- 타입 좁히기 하나 때문에, 데이터가 있을 때만 그리는 안쪽 컴포넌트를 따로 만들지 않는다.  
  한 컴포넌트 안에서 조회 상태나 hook 이 준 `status` 로 고른다.
- 목록의 `key` 는 데이터의 id 로 준다.  
  배열 index 를 쓰면 줄이 끼거나 빠질 때 한 줄이 다른 줄의 상태를 이어받는다.
- 컴포넌트 안에서 컴포넌트를 정의하지 않는다.  
  안에서 정의한 컴포넌트는 렌더마다 새 타입이 되어 상태와 DOM 이 사라진다.  
  부모 값은 props 로 넘긴다.
- React 가 그린 요소는 `document.querySelector` 로 찾지 않고 ref 로 잡는다.  
  속성, class, 값도 직접 바꾸지 않고 상태로 그린다.  
  직접 바꾸면 React 가 아는 값과 화면이 어긋난다.  
  ref 로는 포커스, 스크롤, 크기 재기만 한다.
- 태그는 뜻에 맞게 고른다.  
  `<div>` 는 배치만 하는 묶음일 때 쓴다.
- 입력 칸에는 `<label>` 로 이름을 붙인다.  
  `<section>` 은 제목을 붙일 수 있는 덩어리에만 쓰고, 제목 단계(`h1`~`h6`)를 건너뛰지 않는다.  
  `<main>` 은 feature 가 그리지 않는다.

### 겹친 목록

```tsx
// 피할 형태 - map 이 겹치고, 그 안에서 보일 댓글을 거른다
{posts.map((post: Post): JSX.Element => (
  <article key={post.id}>
    <h2>{post.title}</h2>
    {comments
      .filter((comment: Comment): boolean => comment.postId === post.id)
      .map((comment: Comment): JSX.Element => (
        <p key={comment.id}>{comment.body}</p>
      ))}
  </article>
))}
```

```tsx
// 이렇게 쓴다 - hook 이 게시글마다 댓글을 묶어 돌려주고, components/post-list.tsx 는 한 줄만 그린다
{postThreads.map((postThread: PostThread): JSX.Element => (
  <PostThreadItem key={postThread.post.id} postThread={postThread} />
))}

// 같은 파일 아래쪽 - 안쪽 목록은 내보내지 않는 이 컴포넌트가 그린다
function PostThreadItem({postThread}: { postThread: PostThread }): JSX.Element {
  return (
    <article>
      <h2>{postThread.post.title}</h2>
      {postThread.comments.map((comment: Comment): JSX.Element => (
        <p key={comment.id}>{comment.body}</p>
      ))}
    </article>
  );
}
```

## 모르는 것

- 주소 매개변수.  
  컴포넌트는 `useParams` 를 읽지 않는다.  
  무엇을 그릴지는 props(id 등)로 받는다.  
  링크 주소는 공용 코드의 경로 상수에서 가져온다.
- 화면 틀.  
  본문 여백 같은 화면 틀은 라우트 화면이 감싼다.
- 다른 기능.  
  다른 feature 의 컴포넌트를 import 하지 않는다.  
  함께 그려야 하면 라우트 화면이 조립한다.
- HTTP 창구.  
  컴포넌트는 `useQuery` 와 `useMutation` 에 `api/` 의 조회 옵션과 요청 함수를 넘기기만 한다.
- 목록 계산.  
  컴포넌트는 목록을 거르거나 정렬하거나 합치지 않는다.  
  hook 이 계산한 값을 받아 그린다.

## 위아래와 잇는 자리

- 위: 라우트 화면이 구분 값(예: 게시글 id)만 props 로 넘긴다.  
  받은 데이터를 넘기지 않는다.
- 아래: 조회 하나를 그대로 그리면 `api/` 의 조회 옵션을 `useQuery` 에 넘긴다.  
  합치기, 계산, 변경이 있으면 `hooks/` 의 hook 을 부른다.  
  `types.ts` 의 타입과 `utils/` 의 표시용 변환 함수도 쓴다.

## StrictMode

`StrictMode` 가 켜진 개발 환경에서 이 스킬이 지킬 것:

- 렌더 중에 props 와 hook 이 준 값을 고치지 않는다.  
  두 번 렌더되면 두 번 고쳐진다.
- `useState` 초기화 함수와 갱신 함수는 순수하게 쓴다.

## 라이브러리는 공식 문서 모양으로 쓴다

라이브러리를 부르는 코드는 그 라이브러리 공식 문서의 예제 모양을 따른다.  
문서에 없는 래퍼, 상수, 요청 함수 층을 만들지 않는다.  
문서와 다르게 써야 하면 그 이유를 한 줄 주석으로 단다.  
예시 코드가 따른 공식 문서는 그 코드나 규칙 문장 가까이의 `출처:` 줄에 있다.

라이브러리는 공식 문서에 나온 API 와 옵션만 쓴다.  
라이브러리를 직접 건드리거나 라이브러리가 맡은 일을 밖에서 다시 제어하지 않는다.

- 문서에 없는 내부 속성, 비공개 함수를 읽거나 고치지 않는다.
- `node_modules` 의 소스를 고치거나 patch 하지 않는다.
- 라이브러리가 그린 DOM 이나 라이브러리가 정한 값을 밖에서 다시 바꾸지 않는다(이벤트마다 값을 되돌리기 등).

문서에 없는 동작은 라이브러리가 지켜 주지 않는다.  
버전이 바뀌면 경고 없이 깨지고, 그때 그 코드를 누가 책임지고 무엇을 근거로 고칠지 알 수 없다.  
공식 문서에 있는 기능으로 안 되면 코드를 쓰기 전에 사용자에게 알린다.

## 렌더를 줄일 때

부모가 다시 렌더되면 자식도 모두 다시 렌더된다.  
받은 props 가 그대로여도 그렇다.  
`memo` 로 감싼 컴포넌트는 이번 props 와 지난 props 를 키마다 `Object.is` 로 비교해(얕은 비교) 모두 같으면 다시 렌더하지 않고 지난 결과를 쓴다.

- `memo` 는 부모 때문에 생기는 렌더만 건너뛴다.  
  자기 `useState` 나 읽는 Context 값이 바뀌어 생기는 렌더는 막지 않는다.
- 얕은 비교는 함수와 객체를 참조로 비교한다.  
  부모가 렌더마다 새로 만드는 값을 넘기면 비교는 늘 "다르다" 가 되고, `memo` 는 비교 비용만 더한다.

| 넘기는 값                             | 렌더마다 새 참조인가 | `memo` 비교 결과 |
|---------------------------------------|----------------------|------------------|
| 숫자, 문자열, boolean                 | 아니다               | 값이 같으면 같음 |
| `useState` 의 값과 setter             | 아니다               | 같음             |
| `() => onSelect(post.id)` 인라인 함수 | 그렇다               | 늘 다름          |
| `{ a: 1 }`, `[1, 2]` 같은 리터럴      | 그렇다               | 늘 다름          |
| `children` 으로 넘긴 JSX              | 그렇다               | 늘 다름          |

```tsx
// 피할 형태 - PostRow 는 memo 지만 부모가 렌더마다 새 함수를 넘겨서 줄이 모두 다시 렌더된다
{posts.map((post: Post): JSX.Element => (
  <PostRow key={post.id} post={post} onSelect={() => onSelect(post.id)} />
))}

// 이렇게 쓴다 - 바뀌지 않는 함수를 넘기고, 줄이 자기 id 를 넣어 부른다
{posts.map((post: Post): JSX.Element => <PostRow key={post.id} post={post} onSelect={onSelect} />)}
```

- `memo` 는 Profiler 로 느린 컴포넌트를 확인한 뒤에만 더한다.  
  그 전에 바뀌는 상태를 그 상태를 쓰는 작은 컴포넌트로 내리거나, 바뀌지 않는 자식을 `children` 으로 바깥에서 받는다.
- `memo` 를 더하면 그 자식에게 넘기는 함수와 객체 props 가 렌더마다 새 참조가 아닌지 함께 본다.
- 이름이 비슷한 `useMemo` 는 컴포넌트가 아니라 계산 결과 값을, `useCallback` 은 함수를 렌더 사이에 같게 유지한다.  
  받는 쪽이 `memo` 가 아니면 참조를 지켜도 자식은 어차피 다시 렌더된다.

출처: [React memo][memo]

## 스타일

색, 크기, 배치, 여백은 그 컴포넌트 옆 CSS 모듈 파일(`<파일 이름>.module.css`)에 쓴다.
TSX 에는 무엇을 그리는지만 남긴다.
모양을 고칠 때 CSS 파일만 열면 되고, 그리는 코드를 고칠 때 스타일 코드를 함께 읽지 않아도 된다.

- `className` 에는 CSS 모듈 클래스 하나만 준다(`className={styles.item}`).
  클래스 이름은 모양이 아니라 역할로 짓는다(`.grayText` 가 아니라 `.hint`).
- `style` 속성, 클래스를 여러 개 이어 쓴 문자열, `cn()`, `clsx()` 를 쓰지 않는다.
- 상태에 따라 모양이 바뀌면 상태를 `data-*`, `aria-*` 속성으로 넘기고, CSS 가 그 속성을 보고 모양을 고른다.
- 실행 중에 계산되는 값(막대 폭, 색)도 `style` 에 넣지 않는다.
  SVG 속성(`<rect width="40%">`, `fill`)이나 `data-*` 속성으로 넘긴다.

```tsx
// 피할 형태 - 모양과 상태 분기가 TSX 에 섞여 있다
<li className={cn("flex gap-2 px-3", isSelected && "bg-muted")}>

// 이렇게 쓴다 - 상태만 속성으로 넘긴다. CSS 의 .item[data-selected="true"] 가 배경을 정한다
<li className={styles.item} data-selected={isSelected}>
```

## 판단 기준

| 상황                                                | 이렇게 한다                                                              | 이렇게 하지 않는다                          |
|-----------------------------------------------------|--------------------------------------------------------------------------|---------------------------------------------|
| 조회 하나를 그대로 그린다                           | 컴포넌트에서 `useQuery(xxxOptions())` 를 바로 부른다                     | 이름만 바꿔 돌려주는 hook 파일을 만든다     |
| 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기가 있다  | `hooks/use-<컴포넌트>.ts` 에 두고 컴포넌트는 그 hook 을 한 번 부른다     | 그리는 코드 사이에 섞어 쓴다                |
| 날짜 하나를 꾸며 그린다                             | 컴포넌트가 `utils/` 의 표시용 변환 함수를 부른다                         | 그 호출 하나로 hook 파일을 만든다           |
| 열림 상태를 그 컴포넌트만 쓴다                      | 컴포넌트 안 `useState` 에 둔다                                           | 그 상태 하나를 위한 hook 파일을 만든다      |
| 따로 떼어 쓰는 조각이 서버 데이터를 쓴다            | 그 조각이 직접 받는다                                                    | 라우트 화면이 받아 props 로 나눠 준다       |
| 같은 조회를 두 조각이 쓴다                          | 둘 다 같은 조회 옵션으로 `useQuery` 를 부른다. 요청은 한 번이다          | 공통 부모로 올려 props 로 넘긴다            |
| 안쪽 조각(목록 한 줄, 버튼 하나)을 한 곳에서만 쓴다 | 같은 파일에 두고 내보내지 않는다                                         | 조각마다 파일을 만든다                      |
| 컴포넌트가 그리는 것을 한 문장으로 말할 수 있다     | 길어도 나누지 않는다                                                     | 줄 수만 보고 나눈다                         |
| 한 컴포넌트가 두 가지를 그린다(목록과 작성 창)      | 둘로 나눈다                                                              | 한 파일에 분기로 둔다                       |
| 목록 한 줄이 몇 줄을 넘거나 조건이 들어간다         | 이름 붙인 컴포넌트로 뺀다                                                | `map` 콜백 안에 길게 쓴다                   |
| props 가 늘어 변형마다 설정 prop 이 붙는다          | `children` 으로 안에 들어갈 것을 받는다. 모드마다 props 가 다르면 나눈다 | 설정 prop 을 계속 더한다                    |
| props 가 세 단계 넘게 그대로 지나간다               | 먼저 `children` 으로 조합한다. Context 는 깊은 곳 여럿이 읽을 때만 둔다  | 조합을 피하려고 Context 부터 만든다         |
| 렌더가 느려 보인다                                  | Profiler 로 잰 뒤 상태를 쓰는 곳 가까이 내리거나 `children` 으로 받는다  | 재지 않고 `memo`, `useCallback` 으로 감싼다 |
| 받은 대상이 바뀌면 화면 상태를 처음으로 되돌린다    | 부모가 `key={대상 id}` 를 주어 새로 그린다                               | effect 로 상태를 다시 맞춘다                |

## 작업 순서

### 쓰는 순서

1. 조회 여럿 합치기, 목록 계산, 서버 값 바꾸기가 있으면 hook 을 먼저 쓴다.  
   컴포넌트가 그릴 값을 이름 붙인 타입으로 정한다.
2. 컴포넌트는 `useQuery` 나 그 hook 을 부르고 받은 값을 그린다.  
   불러오는 중, 첫 실패, 다 받음 세 상태를 모두 그린다.

완료 기준: 새로 만든 파일마다 무엇이 좋아지는지 한 문장으로 말할 수 있다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다.  
   걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 테스트

- 테스트는 검사하는 파일 옆 `<파일>.test.ts(x)` 에 둔다.  
  대상 저장소가 `__tests__/` 폴더를 쓰면 그것을 따른다.
- 테스트는 `@/lib/api-client` 모듈을 mock 해서 서버 응답을 돌려준다.  
  HTTP 라이브러리나 `fetch` 를 mock 하지 않는다.  
  돌려주는 값은 서버가 실제로 보내는 모양 그대로 적는다.
- 서버 캐시 client 는 테스트마다 새로 만들고 `retry: false` 로 둔다.  
  재시도가 남으면 실패가 늦게 드러난다.
- 테스트 하나는 한 가지만 검사한다.  
  사용자가 보는 결과(문장, 버튼, 목록)를 검사한다.  
  상태 값 같은 내부는 검사하지 않는다.
- 새 테스트는 검사하는 줄을 잠깐 꺼서 실패하는지 한 번 확인한 뒤 되돌린다.  
  통과만 보면 아무것도 검사하지 않는 테스트와 구별되지 않는다.
- 번역 설정을 불러오지 않은 테스트에서는 `t` 가 번역 키를 그대로 돌려준다.  
  문장은 번역 키로 찾는다.
- 불러오는 중은 `getByRole("status")` 로 찾는다.
- 다시 받기 실패는 이렇게 만든다.  
  첫 응답 mock 뒤에 거절 mock 을 둔다.  
  첫 화면을 본 다음 `queryClient.refetchQueries` 를 부른다.

출처: [Testing Library 쿼리][testing-queries]

```tsx
// post-list.test.tsx - HTTP 창구를 mock 하고 사용자가 보는 결과를 검사한다
const { apiClient } = vi.hoisted(() => ({ apiClient: { get: vi.fn() } }));
vi.mock("@/lib/api-client", () => ({ apiClient: apiClient }));

it("첫 조회가 실패하면 다시 시도 버튼으로 다시 받는다", async () => {
  apiClient.get.mockRejectedValueOnce(new Error("failed")).mockResolvedValueOnce({ data: posts });
  // 테스트마다 새 캐시를 쓰고, 재시도를 꺼서 실패가 바로 드러나게 한다
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={queryClient}>
      <PostList />
    </QueryClientProvider>,
  );

  await userEvent.click(await screen.findByRole("button", { name: "common.retry" }));

  expect(await screen.findByText("공개 글")).toBeTruthy();
});
```

## 끝내기 전 검사

```bash
F=src/features
# 컴포넌트가 HTTP 창구를 직접 부르거나 주소 매개변수를 읽지 않는지
grep -rnE '@/lib/api-client|useParams' $F/*/components | grep -v '\.test\.'
# 오류 객체의 message 를 화면에 그리지 않는지
grep -rn '\.message' $F/*/components | grep -v '\.test\.'
# 컴포넌트가 변경을 직접 부르는지. 나온 줄마다 버튼 하나만 쓰는 변경인지 본다
grep -rnE '\buse(Mutation|QueryClient|Queries)\(' $F/*/components | grep -v '\.test\.'
# 컴포넌트가 요청 함수를 바로 부르는지. 나온 줄마다 요청 함수를 useMutation 에만 넘기는지 본다
grep -rnE 'from "@/features/[^/]+/api/' $F/*/components | grep -v '\.test\.' | grep -vE '\{ *(\w+Options,? *)+\}'
# useQuery 를 두 번 이상 부르는 파일. 한 컴포넌트가 함께 부르면 hook 으로 합친다
grep -rcE '\buseQuery\(' $F/*/components --include='*.tsx' | grep -vE '\.test\.|:[01]$'
# 컴포넌트가 목록 계산을 하지 않는지. 나온 줄마다 hook 으로 옮길 목록 계산인지 본다
grep -rnE '\.(filter|sort|toSorted|reduce)\(' $F/*/components | grep -v '\.test\.'
```

- 앞의 두 명령은 아무것도 출력하지 않아야 한다.
- 뒤의 네 명령은 나온 줄마다 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                                                                               | 어긋나는 규칙                                |
|--------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| 라우트 화면이 `useQuery` 결과를 목록, 상세 조각에 props 로 넘긴다                                                  | 따로 떼어 쓰는 조각은 직접 받는다            |
| 컴포넌트가 조회 여럿의 상태를 맞춰 보거나, 버튼 하나보다 넓게 쓰는 변경을 부른다                                   | 합치기와 변경은 hook 에 둔다                 |
| 조회 하나를 그대로 돌려주는 hook 파일이나, 한 곳만 쓰는 안쪽 조각(목록 한 줄, 버튼 하나, 창 안 내용)의 파일이 있다 | 떼어 낼 것이 있을 때만 파일로 뺀다           |
| 컴포넌트가 목록을 거르거나 정렬하거나 합친다                                                                       | 목록 계산은 hook 이 하고 그릴 값만 돌려준다  |
| 컴포넌트나 hook 이 HTTP 창구나 HTTP 라이브러리를 import 한다                                                       | 요청은 `api/` 를 거친다                      |
| 오류 객체의 `message` 를 화면에 그린다                                                                             | 화면에는 번역 문장만 그린다                  |
| 테스트가 `fetch` 나 HTTP 라이브러리를 mock 한다                                                                    | 테스트는 HTTP 창구 모듈을 mock 한다          |
| 다시 받기 실패에 받아 둔 목록을 지우고 실패 화면을 그린다                                                          | 마지막 값 위에 경고를 얹는다                 |
| `key={index}` 이거나 컴포넌트 안에서 컴포넌트를 정의한다                                                           | key 는 id, 컴포넌트는 파일 최상위에 둔다     |
| JSX 의 `map` 안에 `map` 이 있다                                                                                    | 안쪽 목록은 이름 붙인 컴포넌트로 뺀다        |
| `querySelector`, `classList` 로 React 가 그린 요소를 다룬다                                                        | DOM 은 ref 와 상태로 다룬다                  |
| 잰 기록 없이 `memo`, `useCallback`, `useMemo` 를 더한다(Context `value` 는 뺀다)                                   | Profiler 로 잰 뒤에만 감싼다                 |
| `memo` 로 감싼 자식에게 인라인 함수나 객체 리터럴을 넘긴다                                                         | `memo` 자식에게는 바뀌지 않는 참조를 넘긴다  |
| `{count && <A />}` 처럼 숫자가 `&&` 왼쪽에 있다                                                                    | `0` 이 그려지므로 삼항으로 `<></>` 를 고른다 |
| TSX 에 `style` 속성, 이어 쓴 클래스 문자열, `cn()` 이 있다                                                         | 스타일은 CSS 모듈 파일에 둔다                |

[queries]: https://tanstack.com/query/latest/docs/framework/react/guides/queries
[testing-queries]: https://testing-library.com/docs/queries/about
[memo]: https://react.dev/reference/react/memo
