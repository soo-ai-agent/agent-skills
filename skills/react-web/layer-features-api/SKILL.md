---
name: layer-features-api
description: >-
  기능 폴더의 요청, 타입, 계산(`api/`, `types/`, `utils/`) 작성 규칙. 조회 옵션(queryOptions)과 변경 요청 함수,
  서버 응답 타입, React 를 모르는 계산 함수, feature 끼리 import 하지 않는 법을 정한다. 요청, 응답 타입, 계산 함수를
  쓰거나 고치거나 리뷰할 때 사용한다. "요청 추가", "응답 타입", "queryKey", "다른 feature 를 import 해도 되나"
  요청에도 사용한다.
applies-to: [react-web]
---

# 요청, 타입, 계산

기능 하나의 서버 요청, 화면을 모르는 계산, 타입을 그 기능 폴더 안에 둔다. 컴포넌트와 hook 이 이것을 쓰고, 이것은
컴포넌트와 hook 을 모른다. 모든 요청이 지나는 HTTP 창구와 서버 캐시 client 는 공용 코드가 맡는다.

features 계층(`src/features/<기능>/`)의 한 부분이다. 업무 기능 하나에 속한 코드를 한 폴더에 모은다. import 흐름
`공용 코드 -> features -> app` 의 가운데다. feature 는 공용 코드만 import 하고, 다른 feature 와 app 은 import 하지
않는다. 두 feature 가 한 화면에 필요하면 라우트 화면이 둘을 조립한다.

## 한눈에

- 맡는 파일: `src/features/<기능>/` 의 `api/`(요청), `utils/`(계산), `types/`(타입).
- 하는 일: 기능 하나의 서버 요청, 화면을 모르는 계산, 서버 응답 타입을 그 기능 폴더 안에 둔다.
- 꼭 지킬 것:
  - 요청은 공용 코드의 HTTP 창구로만 보낸다. 자원 하나에 파일 하나를 두고, 그 자원의 요청을 모두 그 파일에 적는다.
  - queryKey 는 요청 파일의 `queryOptions` 에만 적는다.
  - 요청 함수는 오류를 잡지 않는다. 실패는 `isError` 로 화면까지 올라간다.
  - 응답 타입은 서버 코드를 열어 보고 읽기 전용으로 적는다. 받는 쪽에서 빈 값을 채우지 않는다.
  - `api/`, `utils/`, `types/` 의 파일은 React, 컴포넌트, hook, app, 다른 feature 를 import 하지 않는다.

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
- 서버 데이터는 서버 캐시 하나에만 둔다. 화면 상태에 복사하지 않는다.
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

### `src/features/<기능>/api/<자원>`

자원 하나에 파일 하나. 그 자원의 조회, 만들기, 고치기, 지우기 요청을 한 파일에 함께 둔다. 조회는 `queryOptions` 로 queryKey 와 queryFn 을 묶어 두고, 변경은 요청 함수로 둔다.

출처: [TanStack Query Query Options][query-options]

```ts
// src/features/posts/api/posts.ts: 게시글의 요청을 한 파일에 모은다
import { queryOptions } from "@tanstack/react-query";
import type { AxiosResponse } from "axios";

import { REFRESH_INTERVAL_MS } from "@/config/refresh-interval";
import type { CreatePostForm } from "@/features/posts/types/create-post-form";
import type { Post } from "@/features/posts/types/post";
import type { UpdatePostForm } from "@/features/posts/types/update-post-form";
import { apiClient } from "@/lib/api-client";

// 조회는 queryKey 와 queryFn 을 queryOptions 로 묶는다
export function postsOptions() {
  return queryOptions({
    queryKey: ["posts"],
    queryFn: async (): Promise<readonly Post[]> => {
      const response: AxiosResponse<readonly Post[]> = await apiClient.get<readonly Post[]>("/posts");
      return response.data;
    },
    refetchInterval: REFRESH_INTERVAL_MS.posts,
  });
}

// 상세 조회의 queryKey 는 목록 queryKey 아래에 둔다
export function postOptions(postId: string) {
  return queryOptions({
    queryKey: ["posts", postId],
    queryFn: async (): Promise<Post> => {
      const response: AxiosResponse<Post> = await apiClient.get<Post>(`/posts/${encodeURIComponent(postId)}`);
      return response.data;
    },
  });
}

// 변경 요청은 함수로 두고, 캐시 갱신은 부르는 쪽 useMutation 이 정한다
export async function createPost(form: CreatePostForm): Promise<Post> {
  const response: AxiosResponse<Post> = await apiClient.post<Post>("/posts", form);
  return response.data;
}

// 무엇을 고칠지는 id 로 받는다
export async function updatePost(postId: string, form: UpdatePostForm): Promise<Post> {
  const response: AxiosResponse<Post> = await apiClient.put<Post>(`/posts/${encodeURIComponent(postId)}`, form);
  return response.data;
}

// 서버는 본문 없이 성공만 알린다
export async function deletePost(postId: string): Promise<void> {
  await apiClient.delete(`/posts/${encodeURIComponent(postId)}`);
}
```

출처: [TanStack Query Mutation 뒤 무효화][invalidations]

목록 queryKey `["posts"]` 로 무효화하면 그 아래의 상세 queryKey `["posts", postId]` 도 함께 다시 받는다.
삭제한 게시글의 상세를 다시 받으면 404 가 난다. 그래서 삭제한 쪽이 그 상세 캐시를 `removeQueries` 로 버린다.

- 주소는 그 요청을 보내는 파일 안에 직접 적는다. 주소를 모으는 중앙 파일을 두지 않는다.
- 주소는 요청마다 전체를 문자열 그대로 적는다. 앞부분이 여러 요청에서 반복되어도 상수로 빼지 않는다. 주소로
  검색했을 때 그 요청이 바로 나오게 하기 위해서다.
- 주소에 넣는 id 같은 동적 조각은 `encodeURIComponent` 로 감싼다.
- `queryOptions` 는 hook 이 아니라 요청 파일에 둔다. 라우터 loader 처럼 hook 이 아닌 곳도 그 옵션을 쓰기
  때문이다. hook 파일에 두면 loader 가 hook 파일을 import 하게 된다.
- 요청 함수 하나는 한 종류의 데이터만 받는다. `getPostWithComments` 처럼 여러 자원을 합친 변형을 만들지 않는다.
  합친 값이 필요하면 따로 받아 hook 이나 라우트 화면에서 조합한다.

```ts
// 피할 형태 - 화면에서 queryKey 를 직접 적는다. 갱신할 때 같은 배열을 맞춰 적어야 한다
useQuery({ queryKey: ["posts"], queryFn: fetchPosts });
```

```ts
// 피할 형태 - 요청 함수가 오류를 삼키고 빈 값을 돌려준다. 화면은 실패를 "게시글 없음" 으로 그린다
export async function getPosts(): Promise<readonly Post[]> {
  try {
    const response: AxiosResponse<readonly Post[]> = await apiClient.get<readonly Post[]>("/posts");
    return response.data;
  } catch {
    return [];
  }
}
```

### `src/features/<기능>/utils/<이름>`

React 를 모르는 순수 함수. 예: 검색어로 거르기, 표시용 날짜 바꾸기.

- 인자로 받은 목록과 객체를 제자리에서 고치지 않는다. `sort()` 대신 `toSorted()` 처럼 새 값을 만든다.
- 업무 판단(예: 상태를 보고 공개할 수 있는지 정하기)은 그 기능의 `utils/` 에 둔다. 공용 코드로 내리는 계산은
  업무를 모르는 계산뿐이다.
- 화면 값을 만드는 함수에 목록 계산(합계, 상위 N개)이 섞여 길어지면 그 계산만 같은 폴더의 작은 파일로 나눈다.
  같은 계산을 두 함수 이상이 쓰거나, 계산을 빼면 조립만 남을 때만 나눈다. 둘 다 아니면 나누지 않는다.
- 파일 이름은 `utils.ts`, `helpers.ts` 대신 다루는 대상으로 짓는다(예: `filter-posts.ts`).

```ts
// src/features/posts/utils/filter-posts.ts: React 를 모르는 순수 함수
import type { Post } from "@/features/posts/types/post";
import { PostStatus } from "@/features/posts/types/post-status";

export function filterPosts(posts: readonly Post[], keyword: string): readonly Post[] {
  const publishedPosts: readonly Post[] = posts.filter((post) => post.status === PostStatus.Published);
  if (!keyword) {
    return publishedPosts;
  }
  const lowerKeyword: string = keyword.toLowerCase();
  return publishedPosts.filter((post) => post.title.toLowerCase().includes(lowerKeyword));
}
```

```ts
// src/features/posts/utils/filter-posts.test.ts: 계산 함수는 React 없이 바로 테스트한다
import { describe, expect, it } from "vitest";

import type { Post } from "@/features/posts/types/post";
import { PostStatus } from "@/features/posts/types/post-status";

import { filterPosts } from "./filter-posts";

function createPost(id: string, title: string, status: PostStatus): Post {
  return { id: id, title: title, body: "", status: status, createdAt: "2026-01-01T00:00:00Z" };
}

const posts: readonly Post[] = [
  createPost("1", "React 시작하기", PostStatus.Published),
  createPost("2", "react 임시 글", PostStatus.Draft),
  createPost("3", "라우터 정리", PostStatus.Published),
];

describe("filterPosts", () => {
  it("공개한 게시글 중 제목에 검색어가 든 것만 대소문자 없이 남긴다", () => {
    expect(filterPosts(posts, "REACT").map((post) => post.id)).toEqual(["1"]);
  });

  it("검색어가 비면 공개한 게시글을 모두 남긴다", () => {
    expect(filterPosts(posts, "").map((post) => post.id)).toEqual(["1", "3"]);
  });
});
```

### `src/features/<기능>/types/<이름>`

이 기능의 서버 응답 타입과 입력값 타입. 파일 하나에 타입 하나. 두 기능 이상이 쓰는 타입은 공용 타입 폴더에 둔다.

- 서버 스키마에서 만든 타입(예: OpenAPI 생성 타입)이 있으면 그것을 먼저 쓴다. 같은 필드를 손으로 다시 적은 타입은
  두지 않는다. 손으로 적은 타입은 서버가 바뀌어도 타입 검사가 알려 주지 않는다.
- 생성 타입의 필드가 너무 넓을 때가 있다(값이 정해진 몇 개인데 `string`). 이때는 프론트에서 타입을 다시 적지 않고
  서버 스키마를 좁힌다.
- 서버로 보내는 요청 타입, 서버에서 받는 응답 타입, 서버가 보내는 값 목록의 enum 은 이름을 서버 스키마의 이름과 글자
  하나까지 같게 적는다. 다른 이름을 붙이면 서버 쪽 이름으로 검색했을 때 프론트 코드가 나오지 않는다.
- 프론트에만 있는 타입(화면에 그릴 값, 입력 상태)은 위 이름 규칙의 대상이 아니다.
- id 처럼 어떤 문자열이든 올 수 있는 값은 enum 으로 만들지 않고 `string` 으로 둔다.
- 서버가 보내는 값 목록의 enum 은 `types/` 에 한 번만 둔다. 값은 서버 Enum 값과 글자 하나까지 같은 문자열로 적는다.
  빈 문자열 같은 값에도 이름을 붙인다(`None = ""`).
- 생성 타입에 같은 목록이 있으면 둘이 같은지 타입 검사로 묶는다. 그러면 서버가 값을 바꿀 때 컴파일이 깨진다.
- 정해진 값 중 하나를 돌려주는 함수는 반환 타입을 enum 으로 적고 enum 값을 돌려준다.
- 모양이 다른 응답을 빈 값으로 채워 기존 타입처럼 꾸미지 않는다. 받은 필드만 가진 타입을 따로 둔다.

```ts
// src/features/posts/types/post-status.ts: 정해진 값 목록은 enum 으로 적는다
export enum PostStatus {
  Draft = "draft",
  Published = "published",
}
```

```ts
// src/features/posts/types/post.ts: 서버 응답 모양 그대로, 읽기 전용으로 적는다
import type { PostStatus } from "@/features/posts/types/post-status";

export type Post = {
  readonly id: string;
  readonly title: string;
  readonly body: string;
  readonly status: PostStatus;
  readonly createdAt: string;
};
```

```ts
// src/features/posts/types/create-post-form.ts: 작성 창의 입력값
export type CreatePostForm = {
  readonly title: string;
  readonly body: string;
};
```

```ts
// src/features/posts/types/update-post-form.ts: 수정 창의 입력값. 서버가 받는 수정 요청 모양이다
export type UpdatePostForm = {
  readonly title: string;
  readonly body: string;
};
```

```ts
// 피할 형태 - 받는 쪽에서 응답 모양을 짐작해 메운다. 서버와 타입 선언이 어긋났다는 신호다
const posts = Array.isArray(response.data) ? response.data : (response.data.posts ?? []);
```

## 맡는 일

- 요청은 공용 코드의 HTTP 창구로만 보낸다. 기능 안에서 HTTP 라이브러리를 직접 import 하지 않는다.
- 응답 타입은 그 주소를 받는 서버 함수를 열어 보고 적는다. 받는 쪽에서 빈 값 채우기나 모양 검사를 하지 않는다.
- 서버 응답 타입의 필드는 읽기 전용으로 적는다. 값이 정해진 몇 개 중 하나인 필드는 enum 으로 적는다.
- queryKey 는 요청 파일의 `queryOptions` 에만 적는다. 화면은 옵션을 넘긴다. 갱신할 때는 `xxxOptions().queryKey` 를 쓴다.
- 변경 뒤 어느 캐시를 다시 받을지는 부르는 쪽 `useMutation` 의 `onSuccess` 가 정한다.
- 요청 함수는 오류를 잡지 않는다. 실패는 `useQuery`, `useMutation` 의 `isError` 로 화면까지 올라간다.
- 조회 주기 같은 숫자는 공용 코드의 설정 상수에서 가져다 쓴다.

## 모르는 것

- 컴포넌트와 화면. 요청 함수와 계산 함수는 React 를 import 하지 않는다.
- 위 폴더. `api/`, `utils/`, `types/` 의 파일은 같은 기능의 `components/`, `hooks/` 와 app 을 import 하지 않는다.
- 다른 기능. 다른 feature 의 요청이나 타입을 import 하지 않는다.

## 위아래와 잇는 자리

- 위: hook 이 조회 옵션을 `useQuery` 에 넘기고, 요청 함수를 `useMutation` 에 넘긴다. hook 은 목록 계산 함수도 부른다.
- 위: 컴포넌트는 요청을 직접 보내지 않는다. 컴포넌트가 `utils/` 에서 부르는 것은 값 하나를 꾸미는 표시용 변환
  함수뿐이다.
- 아래: 요청 함수가 공용 코드의 `src/lib/api-client.ts` 를 부른다.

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

| 상황                                                | 이렇게 한다                                                       | 이렇게 하지 않는다                    |
|-----------------------------------------------------|-------------------------------------------------------------------|---------------------------------------|
| 계산이 React 를 모른다                              | `utils/` 의 순수 함수로 두고 테스트한다                           | 컴포넌트 안에 쓴다                    |
| 같은 모양이 두 기능에 생겼다                        | 업무를 모르면 공용 코드로 내린다                                  | 한 기능이 다른 기능을 import 한다     |
| 목록의 항목마다 관련 데이터가 필요하다              | 서버가 묶음 주소를 주면 id 묶음으로 한 번에 받는 요청을 둔다      | 목록을 받은 뒤 항목마다 요청을 보낸다 |
| 타입을 좁혔더니 테스트 mock 이 타입 검사에서 깨진다 | 실제 응답을 다시 보고, 타입이 더 좁으면 타입을 실제 모양에 맞춘다 | mock 을 타입에 맞춰 줄인다            |
| 두 기능이 같은 업무 판단을 쓴다                     | 늘 함께 바뀌면 한 기능으로 합치고, 아니면 각 기능에 둔다          | 업무 판단을 공용 코드로 내린다        |

## 작업 순서

### 쓰기 전

1. 이 일이 어느 기능에 속하는지 정한다. `src/features` 에서 같은 업무 낱말의 폴더를 먼저 찾는다.
   완료 기준: 기능 폴더 하나가 정해졌다. 두 기능에 걸치면 라우트 화면에서 조립한다.
2. 쓸 서버 주소의 요청과 응답 모양을 서버 코드에서 연다.
   완료 기준: 응답 타입의 필드를 짐작 없이 적을 수 있다.

### 쓰는 순서

1. `types/`: 응답 타입과 입력값 타입.
2. `api/`: 조회 옵션과 변경 요청 함수.
3. `utils/`: 계산 함수와 그 테스트.

완료 기준: `api/`, `utils/`, `types/` 의 파일이 같은 기능의 위 폴더와 app 을 import 하지 않는다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. 새로 적거나 고친 요청 타입, 응답 타입, enum 의 이름을 서버 스키마에서 검색한다.
   완료 기준: 이름마다 같은 이름이 서버 스키마에 있다.
4. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
F=src/features
# 요청 함수가 오류를 삼키지 않는지
grep -rn 'catch' $F/*/api | grep -v '\.test\.'
# 요청 함수와 계산 함수가 React 를 모르는지
grep -rlnE 'from "react"|from "react-' $F/*/api $F/*/utils | grep -v '\.test\.'
# 요청, 계산, 타입이 컴포넌트, hook, app 을 import 하지 않는지
grep -rnE 'from "(@/app/|\.\./(components|hooks)/|@/[^"]*/(components|hooks)/)' $F/*/api $F/*/utils $F/*/types
# feature 끼리 import 하지 않는지: 나온 줄의 파일 경로와 import 경로의 기능 이름이 다르면 위반이다
grep -rnoE 'from "@/features/[^/"]+' $F
```

- 앞의 세 명령은 아무것도 출력하지 않아야 한다.
- 넷째 명령의 줄마다 `src/features/<기능>/` 과 `@/features/<기능>` 의 기능 이름이 같은지 본다. lint 규칙(예:
  `import/no-restricted-paths`)이 이미 막고 있으면 넷째 명령을 지운다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                               | 어긋나는 규칙                            |
|--------------------------------------------------------------------|------------------------------------------|
| `queryKey: [` 가 `api/` 밖에 있다                                  | queryKey 는 조회 옵션에만 적는다         |
| `@/features/<다른 기능>` 을 import 한다                            | feature 끼리 import 하지 않는다          |
| `api/`, `utils/` 의 파일이 React 를 import 한다                    | 요청과 계산은 React 를 모른다            |
| 요청 함수 안에 `try/catch` 가 있거나 실패하면 빈 값을 돌려준다     | 요청 함수는 오류를 잡지 않는다           |
| 서버 응답이나 그 필드에 `as` 를 붙인다(`as Post`, `as PostStatus`) | 응답 타입과 enum 을 처음부터 맞게 적는다 |
| 주소에 넣은 동적 조각에 `encodeURIComponent` 가 없다               | 동적 조각은 감싼다                       |
| 주소 앞부분을 상수로 빼 템플릿에 넣었다(`` `${POSTS_PATH}/...` ``) | 주소는 전체를 문자열 그대로 적는다       |
| `create-post.ts` 처럼 한 자원의 요청이 파일 여러 개로 나뉘어 있다  | 자원 하나에 파일 하나를 둔다             |
| `getPostWithComments` 처럼 여러 자원을 합친 요청 함수가 있다       | 요청 함수 하나는 한 종류만 받는다        |
| 응답에 없는 필드를 빈 값으로 채워 다른 타입처럼 쓴다               | 모양이 다르면 타입을 따로 둔다           |
| 요청/응답 타입이나 enum 의 이름이 서버 스키마의 이름과 다르다      | 타입 이름은 서버 스키마와 같게 적는다    |
| `utils/` 함수가 인자에 `sort()`, `push()`, `splice()` 를 부른다    | 인자를 제자리에서 고치지 않는다          |

[query-options]: https://tanstack.com/query/latest/docs/framework/react/guides/query-options
[invalidations]: https://tanstack.com/query/latest/docs/framework/react/guides/invalidations-from-mutations
