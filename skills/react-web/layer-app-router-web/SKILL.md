---
name: layer-app-router-web
description: >-
  라우터 파일(`src/app/router.tsx`)의 작성 규칙. 주소와 라우트 화면을 잇는 route 배열, 로그인 확인 loader, 오류 경계,
  화면 단위 지연 로딩, 하위 화면의 children, 빈 주소의 redirect 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "라우트 추가", "로그인 확인", "오류 경계", "지연 로딩" 요청에도 사용한다.
applies-to: [react-web]
---

# 라우터

주소를 보고 그릴 라우트 화면을 고른다. 로그인 확인, 오류 경계, 지연 로딩을 route 배열 한 곳에서 정한다.

app 계층(`src/app`)의 한 부분이다. app 은 import 흐름 `공용 코드 -> features -> app` 의 맨 위다.  
app 은 features 와 공용 코드를 import 하고, 아무도 app 을 import 하지 않는다.

## 한눈에

- 맡는 파일: `src/app/router.tsx`
- 하는 일: 주소에 맞는 라우트 화면을 고른다. 로그인 확인, 오류 경계, 지연 로딩을 route 배열 한 곳에서 정한다.
- 꼭 지킬 것:
  - 로그인 확인은 앱 셸 route 의 `loader` 한 곳에서만 한다. 화면마다 다시 확인하지 않는다.
  - 라우트 화면은 route 단위로 지연 로딩한다. `React.lazy` 와 `Suspense` 로 다시 감싸지 않는다.
  - 메뉴의 하위 화면(상세, 수정)은 그 메뉴 route 의 `children` 에 둔다.
  - 사이드바가 필요 없는 화면(로그인 등)은 앱 셸 밖의 형제 route 로 둔다.
  - 메뉴 이름을 route 의 `handle` 에 다시 적지 않는다.

## 맡는 파일

### `src/app/router.tsx`

주소와 라우트 화면을 잇는 route 배열, 로그인 확인, 오류 경계, 화면 단위 지연 로딩을 둔다.

출처: [React Router Route Object][route-object], [React Router Data Loading][data-loading],
[TanStack Query 의 라우터 연동][query-router]

예시의 주석은 각 route 가 어떤 역할인지 보여 주려고 달았다. 실제 코드에는 이 주석을 옮기지 않는다.

```tsx
// src/app/router.tsx: 루트 -> 로그인 확인과 앱 셸 -> 라우트 화면 순서로 쌓는다
import { createBrowserRouter, redirect } from "react-router";

import { AppLayout } from "@/components/layouts/app-layout";
import { PageErrorBoundary, RootErrorBoundary } from "@/components/errors/error-boundaries";
import { requireAuth } from "@/lib/auth";

export const router = createBrowserRouter([
  {
    path: "/",
    ErrorBoundary: RootErrorBoundary,
    children: [
      // 앱 셸 밖의 화면
      {
        path: "login",
        lazy: async () => {
          const module = await import("./routes/auth/login");
          return { Component: module.LoginRoute };
        },
      },
      // 로그인 확인은 이 loader 한 곳에서만 한다
      {
        loader: requireAuth,
        Component: AppLayout,
        children: [
          {
            // 화면이 실패해도 앱 셸(사이드바)은 남는다
            ErrorBoundary: PageErrorBoundary,
            children: [
              {
                // 보여 줄 화면이 없는 주소(/)는 loader 에서 첫 메뉴로 보낸다
                index: true,
                loader: () => redirect("/posts"),
              },
              {
                // 메뉴 하나의 하위 화면은 그 메뉴 route 의 children 이다
                path: "posts",
                children: [
                  {
                    index: true,
                    lazy: async () => {
                      const module = await import("./routes/app/posts/posts");
                      return { Component: module.PostsRoute };
                    },
                  },
                  {
                    path: ":postId",
                    lazy: async () => {
                      const module = await import("./routes/app/posts/post");
                      return { Component: module.PostRoute };
                    },
                  },
                ],
              },
            ],
          },
        ],
      },
    ],
  },
]);
```

```tsx
// 피할 형태 - 화면마다 로그인을 다시 확인한다
export function PostsRoute(): JSX.Element {
  const user = useQuery(currentUserOptions());
  if (!user.data) {
    return <Navigate to="/login" />;
  }
  ...
}
```

## 맡는 일

- route 를 세 층으로 쌓는다: 루트(최상위 오류 경계) -> 로그인 확인과 앱 셸 -> 앱 셸 아래 라우트 화면들.
- 로그인 확인은 공용 코드의 `requireAuth` 를 route `loader` 한 곳에서 부른다. 화면마다 다시 확인하지 않는다.
- 라우트 화면은 route 단위로 지연 로딩한다. 처음 그 주소에 들어갈 때만 화면 코드를 받는다.
- 앱 셸 안쪽 route 묶음에 오류 경계를 따로 둔다. 화면이 실패해도 사이드바는 남는다.
- 사이드바 같은 틀이 필요 없는 화면(로그인, 전체 화면 도구)은 앱 셸 밖의 형제 route 로 둔다.
- 메뉴 하나의 하위 화면(목록 아래의 상세)은 그 메뉴 route 의 `children` 으로 둔다.
- 로딩 중 화면은 라우터가 맡는다. route 배열에서 화면을 `React.lazy` 와 `Suspense` 로 다시 감싸지 않는다.
  화면 코드를 route 보다 잘게 나누는 일은 실제로 느려진 것을 확인한 뒤에만 한다.
- 화면 사이의 관계는 route 배열의 `children` 구조로만 나타낸다. route 정보를 담는 클래스, 타입, hook 을 따로
  만들지 않는다.
- 메뉴 이름(breadcrumb 의 그룹, 상위 메뉴)을 route 의 `handle` 에 다시 적지 않는다. 메뉴 이름은 주소를 메뉴 설정과
  맞춰 찾는다. 그래서 메뉴 이름은 메뉴 설정 한 곳에만 있다.

## 모르는 것

- 화면 안의 데이터. 라우터는 로그인 확인 말고는 서버 데이터를 받지 않는다.
- 앱 셸의 모양. 라우터는 앱 셸 레이아웃 컴포넌트를 route 의 `Component` 로 걸 뿐이다.
- 로그인 만료(401). 요청하다 401 을 받으면 공용 코드의 HTTP 창구가 로그인 화면으로 보낸다. 라우터는
  loader 나 오류 경계에서 상태 코드를 다시 보지 않는다.

## 위아래와 잇는 자리

- 위: `src/app/app.tsx` 이 라우터 객체를 그린다.
- 아래: route 의 지연 로딩 함수가 라우트 화면 컴포넌트 하나를 돌려준다. 라우터는 화면에 props 를 넘기지 않는다.
  화면은 주소 매개변수를 스스로 읽는다.

## 라이브러리는 공식 문서 모양으로 쓴다

라이브러리를 부르는 코드는 그 라이브러리 공식 문서의 예제 모양을 따른다. 문서에 없는 래퍼, 상수, 요청 함수 층을 만들지 않는다.  
문서와 다르게 써야 하면 그 이유를 한 줄 주석으로 단다.  
예시 코드가 따른 공식 문서는 그 코드나 규칙 문장 가까이의 `출처:` 줄에 있다.

라이브러리는 공식 문서에 나온 API 와 옵션만 쓴다. 라이브러리를 직접 건드리거나 라이브러리가 맡은 일을 밖에서 다시 제어하지 않는다.

- 문서에 없는 내부 속성, 비공개 함수를 읽거나 고치지 않는다.
- `node_modules` 의 소스를 고치거나 patch 하지 않는다.
- 라이브러리가 그린 DOM 이나 라이브러리가 정한 값을 밖에서 다시 바꾸지 않는다(이벤트마다 값을 되돌리기 등).

문서에 없는 동작은 라이브러리가 지켜 주지 않는다.  
버전이 바뀌면 경고 없이 깨지고, 그때 그 코드를 누가 책임지고 무엇을 근거로 고칠지 알 수 없다.  
공식 문서에 있는 기능으로 안 되면 코드를 쓰기 전에 사용자에게 알린다.

## 판단 기준

| 상황                                       | 이렇게 한다                                  | 이렇게 하지 않는다                           |
|--------------------------------------------|----------------------------------------------|----------------------------------------------|
| 새 화면이 메뉴의 하위 화면(상세, 수정)이다 | 그 메뉴 route 의 `children` 에 둔다          | 형제 route(`posts/:postId`)로 둔다           |
| 보여 줄 화면이 없는 주소(`/`)다            | index route 의 `loader` 에서 `redirect` 한다 | 빈 화면을 그리거나 effect 로 옮긴다          |
| 사이드바가 필요 없는 화면이다              | 앱 셸 밖의 형제 route 로 둔다                | 앱 셸 안에서 사이드바를 숨기는 조건을 넣는다 |
| 화면 전에 로그인을 확인해야 한다           | 앱 셸 route 의 `loader` 한 곳에서 확인한다   | 화면마다 확인하고 `<Navigate>` 로 보낸다     |
| 메뉴 이름(breadcrumb)이 화면에 필요하다    | 주소를 메뉴 설정 한 곳과 맞춰 찾는다         | route `handle` 에 이름을 다시 적는다         |
| route 배열에 기대는 코드를 테스트한다      | `createMemoryRouter` 로 실제 route 를 띄운다 | `useMatches` 같은 라우터 hook 을 mock 한다   |

- `useMatches()` 가 돌려주는 index route 의 `pathname` 은 끝에 `/` 가 붙는다(`/posts/`). mock 으로는 이런 실제
  동작을 알 수 없다. 메뉴 주소와 비교하는 코드는 끝의 `/` 까지 생각해서 비교해야 한다.

## 작업 순서

### 쓰는 순서

1. 라우터에 route 를 더한다. 화면 파일은 지연 로딩으로 부른다.

완료 기준: 새 주소로 들어가면 화면이 앱 셸 안에 그려지고, 로그인하지 않은 상태로 들어가면 로그인 화면으로 간다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
# 라우트 화면이 로그인 확인 함수를 다시 부르지 않는지
grep -rn 'requireAuth' src/app/routes
```

- 아무것도 출력하지 않아야 한다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                              | 어긋나는 규칙                             |
|-------------------------------------------------------------------|-------------------------------------------|
| 라우트 화면에 로그인 확인 함수나 `<Navigate to="/login">` 이 있다 | 로그인 확인은 loader 한 곳에서 한다       |
| 라우트 화면을 route 의 `Component` 에 직접 import 해 건다         | 라우트 화면은 지연 로딩한다               |
| 상세 route 가 메뉴 route 의 형제(`posts/:postId`)로 있다          | 하위 화면은 메뉴 route 의 `children` 이다 |
| route 배열에 `React.lazy` 나 `Suspense` 가 있다                   | 로딩 중 화면은 라우터가 맡는다            |
| route 의 `handle` 에 메뉴 이름이 적혀 있다                        | 메뉴 이름은 메뉴 설정 한 곳에 둔다        |
| 테스트가 `useMatches` 같은 라우터 hook 을 mock 한다               | 라우터 테스트는 실제 route 를 띄운다      |

[route-object]: https://reactrouter.com/start/data/route-object
[data-loading]: https://reactrouter.com/start/data/data-loading
[query-router]: https://tanstack.com/query/latest/docs/framework/react/guides/prefetching#router-integration
