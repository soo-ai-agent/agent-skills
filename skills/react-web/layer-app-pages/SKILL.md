---
name: layer-app-pages
description: >-
  라우트 화면(`src/pages`)의 작성 규칙. 주소 하나에 화면 파일 하나를 두고, 주소 매개변수를 읽고, 여러 feature 를 한 화면에
  조립하는 법을 정한다. 화면 추가, 주소 매개변수, 두 기능을 한 화면에 그리기를 쓰거나 고치거나 리뷰할 때 사용한다.
  "화면 추가", "주소 매개변수", "두 기능을 한 화면에" 요청에도 사용한다.
applies-to: [react-web]
---

# 화면

주소 하나를 맡아 주소 매개변수를 읽고, 여러 feature 를 한 화면에 조립한다. 화면 파일은 얇게 둔다.

app 계층의 라우트 화면(`src/pages`)이다. import 흐름은 `공용 코드 -> features -> app` 이다.  
라우트 화면은 features 와 공용 코드를 import 하고, 라우터 파일만 라우트 화면을 import 한다. 라우트 화면끼리는 import 하지 않는다.

## 한눈에

- 맡는 파일: `src/pages/<화면>/` 의 라우트 화면 파일. 주소 하나에 화면 파일 하나를 둔다.
- 하는 일: 주소 매개변수를 읽어 feature 컴포넌트에 id 를 넘기고, 여러 feature 를 한 화면에 조립한다.
- 꼭 지킬 것:
  - 화면은 데이터를 받아 나눠 주지 않는다. feature 컴포넌트가 자기 데이터를 직접 받는다.
  - 경로 매개변수(`useParams`)는 화면이 읽는다. feature 는 `useParams` 를 부르지 않는다.
  - feature 끼리, 라우트 화면끼리 import 하지 않는다. 두 feature 는 화면이 import 해서 잇는다.
  - 따로 실패할 수 있는 영역마다 오류 경계를 둔다.
  - 화면은 `<main>` 을 그리지 않는다. `<main>` 은 앱 셸 한 곳에만 둔다.

## 맡는 파일

### `src/pages/<화면>/`

주소 하나에 화면 파일 하나를 둔다. 라우터 파일(`src/app/router.tsx`)의 route 가 이 파일을 지연 로딩으로 불러온다.

```tsx
// src/pages/posts/posts.tsx: 게시글 목록 화면. 화면 틀 안에 feature 컴포넌트를 배치한다
import { type JSX } from "react";

import { PageContainer } from "@/components/layouts/page-container";
import { CreatePostDialog } from "@/features/posts/components/create-post-dialog";
import { PostList } from "@/features/posts/components/post-list";

export function PostsRoute(): JSX.Element {
  return (
    <PageContainer>
      <CreatePostDialog />
      <PostList />
    </PageContainer>
  );
}
```

출처: [React Router `useParams`][use-params], [React `key` 로 상태 초기화][react-key]

아래 예시의 `CommentList` 는 댓글 기능(`src/features/comments`)이 있다고 치고 쓴 가상의 컴포넌트다.  
화면이 두 feature에 id 만 넘기는 모양을 보이려고 썼다.

```tsx
// src/pages/posts/post.tsx: 게시글 상세 화면. 두 feature 를 화면이 조립한다
import { type JSX } from "react";
import { useParams, type Params } from "react-router";

import { PageContainer } from "@/components/layouts/page-container";
import { CommentList } from "@/features/comments/components/comment-list";
import { PostDetail } from "@/features/posts/components/post-detail";

export function PostRoute(): JSX.Element {
  const params: Readonly<Params<string>> = useParams();
  if (!params.postId) {
    throw new Error("postId 가 없는 주소로 이 화면이 열렸다");
  }
  const postId: string = params.postId;

  // 다른 게시글로 옮겨 가면 key 로 편집 중인 값을 버린다
  return (
    <PageContainer>
      <PostDetail key={postId} postId={postId} />
      <CommentList postId={postId} />
    </PageContainer>
  );
}
```

```tsx
// 피할 형태 - 화면이 데이터를 받아 feature 컴포넌트에 나눠 준다
export function PostRoute(): JSX.Element {
  const { postId = "" } = useParams();
  const postQuery = useQuery(postOptions(postId));
  return <PostDetailContent post={postQuery.data} />;
}
```

### 화면에 조회가 쌓였을 때 옮기는 법

화면에 조회와 계산이 있으면 한 줄씩 "이 값을 누가 그리는가"를 묻고, 그 값을 그리는 feature 로 옮긴다.
화면에는 주소 읽기와 배치만 남긴다.

| 화면에 있던 코드                                        | 옮기는 곳                                                        |
|---------------------------------------------------------|------------------------------------------------------------------|
| 주소가 가리키는 대상이 실제로 있는지 확인하는 조회      | 그 대상의 feature. 있으면 `children` 을 그리는 컴포넌트로 만든다 |
| 불러오는 중, 없음 화면                                  | 위와 같은 컴포넌트                                               |
| 다른 feature 가 그릴 값을 만드는 조회와 `useMemo`       | 그 값을 그리는 feature. id 를 받아 직접 조회한다                 |
| 주소 매개변수 읽기, enum 확인, `Navigate`, feature 배치 | 화면에 남긴다                                                    |

아래 예시의 `PostCheck`, `AuthorPostDetail` 은 화면이 id 만 넘기는 모양을 보이려고 쓴 가상의 컴포넌트다.

```tsx
// 피할 형태 - 화면이 게시글이 있는지 확인하고, 작성자를 받아 게시글 feature 에 넘긴다
export function PostRoute(): JSX.Element {
  const { postId = "", authorId = "" } = useParams();
  const postsQuery: UseQueryResult<Post[], Error> = useGetPosts();
  const authorQuery: UseQueryResult<Author, Error> = useGetAuthor(authorId);
  const authorBadge: AuthorBadge = useMemo(/* authorQuery.data 로 만든다 */);

  if (postsQuery.isLoading || authorQuery.isLoading) return <PostSkeleton />;
  if (postsQuery.isError || !hasPost(postsQuery.data, postId)) return <LoadFailed />;
  return <PostDetail postId={postId} authorBadge={authorBadge} />;
}
```

```tsx
// 이렇게 쓴다 - PostCheck 가 게시글이 있는지 확인하고, AuthorPostDetail 이 작성자를 직접 받는다
export function PostRoute(): JSX.Element {
  const params: Readonly<Params<string>> = useParams();
  if (!params.postId || !params.authorId) return <Navigate replace to="/posts" />;

  return (
    <PageContainer>
      <PostCheck postId={params.postId}>
        <AuthorPostDetail postId={params.postId} authorId={params.authorId} />
      </PostCheck>
    </PageContainer>
  );
}
```

- 두 feature 가 같은 조회를 쓰면 조회 옵션과 응답 타입을 공용 코드에 하나만 두고, feature 마다 그 옵션으로 `useQuery` 를
  부른다. 조회 키가 같으면 요청은 한 번만 나간다.
- 옮긴 뒤 화면 옆 통합 테스트가 그대로 통과하는지 본다. 화면 동작은 바뀌지 않아야 한다.

## 맡는 일

- 경로 매개변수(`useParams`)를 읽어 feature 컴포넌트에 id 같은 구분 값으로 넘긴다. feature 는 `useParams` 를
  부르지 않는다. 검색 매개변수(`useSearchParams`)는 `layer-features-hooks` 의 주소 상태 hook 이 읽는다.
- 본문 너비와 여백 틀(`PageContainer`)을 감싼다. feature 컴포넌트는 화면 틀을 그리지 않는다.
- 화면이 보여 주는 대상이 바뀌면 그 대상을 그리는 컴포넌트에 `key={대상 id}` 를 준다. 그러면 입력값과 펼침
  상태가 처음으로 돌아간다.
- 두 feature 가 한 화면에 필요하면 화면이 둘을 import 해서 props 나 `children` 으로 잇는다. feature 끼리는 import
  하지 않는다.
- 화면의 함수 본문은 개발 중 `StrictMode` 때문에 두 번 돌 수 있다. 그래서
  화면은 본문에서 주소 매개변수를 읽고 feature 를 조립하는 일만 한다. 로그, 요청 같은 부수 효과는 본문에 두지 않는다.
- 화면은 조립한 feature 중 따로 실패할 수 있는 영역마다 오류 경계를 둔다. 한 영역이 실패해도 나머지 feature 는
  그대로 그린다. 화면 전체를 받는 오류 경계는 라우터가 route 에 건다.
- 화면은 `<main>` 을 그리지 않는다. `<main>` 은 앱 셸 한 곳에만 있고, 화면은 그 안에 그려진다. `<main>` 이
  겹치면 화면 읽기 프로그램에 주요 내용이 둘이 된다.
- 조립한 feature 들이 한 화면에서 함께 동작하는지는 화면 옆 통합 테스트가 확인한다.
  - feature 하나의 동작은 그 기능의 테스트가 맡는다. feature 폴더의 테스트는 다른 feature 를 함께 띄우지 않는다.
  - 주소 매개변수를 읽는 화면의 테스트는 `useParams` 를 mock 하지 않는다. `createMemoryRouter` 에 실제
    경로(예: `/posts/:postId`)를 걸어 화면을 띄운다.

## 모르는 것

- 기능 안의 데이터. 화면은 목록이나 상세 데이터를 받아 나눠 주지 않는다. feature 컴포넌트가 자기 데이터를 직접
  받는다.
- 요청 함수. 화면이 직접 서버를 부르지 않는다.
- 다른 라우트 화면의 코드. 여러 화면이 쓰는 코드는 공용 코드로 내린다.

## 위아래와 잇는 자리

- 위: 라우터 파일 `src/app/router.tsx` 의 route 가 `lazy` 로 이 화면 컴포넌트를 돌려준다.
- 아래: feature 컴포넌트에 구분 값(예: 게시글 id)만 넘긴다. 받은 데이터를 넘기지 않는다.

## 라이브러리는 공식 문서 모양으로 쓴다

라이브러리를 부르는 코드는 그 라이브러리 공식 문서의 예제 모양을 따른다.  
문서에 없는 래퍼, 상수, 요청 함수 층을 만들지 않는다.  
문서와 다르게 써야 하면 그 이유를 한 줄 주석으로 단다.  
예시 코드가 따른 공식 문서는 그 코드나 규칙 문장 가까이의 `출처:` 줄에 있다.

라이브러리는 공식 문서에 나온 API 와 옵션만 쓴다. 라이브러리를 직접 건드리거나 라이브러리가 맡은 일을 밖에서 다시
제어하지 않는다.

- 문서에 없는 내부 속성, 비공개 함수를 읽거나 고치지 않는다.
- `node_modules` 의 소스를 고치거나 patch 하지 않는다.
- 라이브러리가 그린 DOM 이나 라이브러리가 정한 값을 밖에서 다시 바꾸지 않는다(이벤트마다 값을 되돌리기 등).

문서에 없는 동작은 라이브러리가 지켜 주지 않는다.  
버전이 바뀌면 경고 없이 깨지고, 그때 그 코드를 누가 책임지고 무엇을 근거로 고칠지 알 수 없다.  
공식 문서에 있는 기능으로 안 되면 코드를 쓰기 전에 사용자에게 알린다.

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

| 상황                                                     | 이렇게 한다                                                                                    | 이렇게 하지 않는다                                            |
|----------------------------------------------------------|------------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| 새 주소가 생겼다                                         | `src/pages/<화면>/` 에 화면 파일 하나, 라우터 파일에 route 하나                                | 기존 화면 파일에 주소별 분기를 넣는다                         |
| 한 화면이 두 feature 를 함께 그린다                      | 화면이 둘을 import 해 배치한다                                                                 | 한 feature 가 다른 feature 를 import 한다                     |
| 화면 파일이 길어졌다                                     | 화면 조각을 그 기능의 `components/` 로 옮긴다                                                  | 라우트 폴더 안에 조각 파일을 쌓는다                           |
| 두 화면이 같은 조각을 쓴다                               | 공용 코드(`src/components` 등)로 내린다                                                        | 다른 라우트 화면의 조각을 import 한다                         |
| 이 화면에서만 쓰는 작은 조각이 있다                      | 화면 파일 안에 둔다. 커지거나 업무 기능에 속하면 그 기능의 `components/` 로 옮긴다             | 업무 판단이 든 조각을 화면 파일에 남긴다                      |
| 주소의 id 가 가리키는 대상이 없을 수 있다                | 그 대상의 feature 가 확인하는 컴포넌트를 두고, 있을 때만 `children` 을 그린다                  | 화면이 조회해 불러오는 중, 없음 화면을 가른다                 |
| 한 feature 가 다른 feature 의 데이터로 만든 값을 그린다  | 그 값을 그리는 feature 가 id 를 받아 직접 조회한다                                             | 화면이나 한 feature 가 값을 만들어 다른 feature 에 넘긴다     |
| 두 feature 가 같은 조회를 쓴다                           | 조회 옵션과 응답 타입을 공용 코드에 하나만 두고, feature 마다 그 옵션으로 `useQuery` 를 부른다 | 한 feature 가 다른 feature 의 hook 이나 `api/` 를 import 한다 |
| 두 feature 가 늘 함께 바뀌어 화면에서 잇는 코드가 커진다 | 두 feature 를 하나로 합친다. 업무를 모르는 공유 부분만 공용 코드로 내린다                      | 업무 규칙을 공용 코드로 내려 두 feature 가 함께 쓴다          |

## 작업 순서

### 쓰기 전

1. 화면이 쓸 feature 컴포넌트가 이미 있는지 `src/features` 에서 찾는다.

완료 기준: 가져다 쓸 컴포넌트와 새로 만들 컴포넌트가 나뉘었다.

### 쓰는 순서

1. 화면 파일을 만든다. 주소 매개변수를 읽고 feature 컴포넌트를 배치하는 일만 한다.
2. 라우터 파일 `src/app/router.tsx` 에 route 를 더한다.
3. 사이드바 메뉴로 여는 화면이면 메뉴 설정에 메뉴를 더한다.
4. 화면 통합 테스트를 화면 파일 옆에 둔다.

완료 기준: 새 주소로 들어가면 화면이 앱 셸 안에 그려지고, 로그인하지 않은 상태로 들어가면 로그인 화면으로 간다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
# 이번에 만들거나 고친 화면이 요청 함수, useQuery, 조회 hook(use-get-*)을 직접 부르지 않는지
F=src/pages
{ git diff --name-only --diff-filter=d -- $F; git ls-files --others --exclude-standard -- $F; } \
  | grep -v '\.test\.' | xargs -r grep -lnE '/api/|useQuery\(|/hooks/use-get-'
# feature 컴포넌트가 화면 틀을 그리지 않는지
grep -rn 'PageContainer' src/features
```

- 두 명령 모두 아무것도 출력하지 않아야 한다.
- 첫째 명령은 이번에 고친 화면만 본다. 이미 있던 화면은 이번 작업 범위가 아니다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                               | 어긋나는 규칙                                 |
|--------------------------------------------------------------------|-----------------------------------------------|
| 화면이 `useQuery` 로 받은 데이터를 feature 컴포넌트에 넘긴다       | 컴포넌트는 자기 데이터를 직접 받는다          |
| 화면이 조회 hook(`use-get-*`)을 부르거나 불러오는 중 화면을 가른다 | 컴포넌트는 자기 데이터를 직접 받는다          |
| feature 컴포넌트가 `useParams` 를 읽는다                           | 주소 매개변수는 화면이 읽는다                 |
| 라우트 화면이 다른 라우트 화면을 import 한다                       | 여러 화면이 쓰는 코드는 공용 코드로 내린다    |
| feature 하나가 실패하면 화면 전체가 오류 화면으로 바뀐다           | 따로 실패할 수 있는 영역마다 오류 경계를 둔다 |
| 화면 파일이 `<main>` 을 그린다                                     | `<main>` 은 앱 셸 한 곳에만 둔다              |
| feature 폴더의 테스트가 다른 feature 를 함께 띄운다                | feature 조립은 화면 옆 통합 테스트가 확인한다 |
| TSX 에 `style` 속성, 이어 쓴 클래스 문자열, `cn()` 이 있다         | 스타일은 CSS 모듈 파일에 둔다                 |

[use-params]: https://reactrouter.com/api/hooks/useParams
[react-key]: https://react.dev/learn/preserving-and-resetting-state#option-2-resetting-state-with-a-key
