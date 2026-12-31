---
name: layer-shared-lib
description: >-
  공용 lib 과 설정의 작성 규칙.
  HTTP 창구, 로그인 만료(401) 처리, 서버 캐시 client, 로그인 확인 함수, 오류 문장 함수, 설정 상수, 공용 타입이
  무엇을 맡고 무엇을 모르는지 정한다.
  이 파일들을 쓰거나 고치거나 리뷰할 때 사용한다.
  "axios 설정", "로그인 만료", "조회 주기 상수", "공용 타입", "공용으로 뺄까" 요청에도 사용한다.
applies-to: [react-web]
---

# lib 과 설정

라이브러리를 이 앱에 맞게 한 번 설정해 두는 곳이다.  
모든 요청이 지나는 HTTP 창구, 앱 전체에 하나인 서버 캐시 client, 로그인 확인, 숫자 설정, 여러 기능이 쓰는 타입을 둔다.

공용 코드(`src/components src/config src/hooks src/lib src/stores src/types src/utils`)의 한 부분이다.  
app 과 features 를 뺀 `src/` 의 폴더들이고, import 흐름 `공용 코드 -> features -> app` 의 맨 아래다.  
공용 코드는 features 와 app 을 import 하지 않는다.  
필요한 값은 인자나 props 로 받는다.

## 한눈에

- 맡는 파일: `src/lib/`(HTTP 창구, 서버 캐시 client, 로그인 확인, 오류 문장), `src/config`, `src/types`
- 하는 일: 라이브러리를 이 앱에 맞게 한 번 설정해 두고, 여러 기능이 함께 쓰는 설정 상수와 타입을 둔다.
- 꼭 지킬 것:
  - HTTP 라이브러리 인스턴스와 서버 캐시 client 는 하나씩만 만든다.
  - 로그인 만료(401)는 HTTP 창구의 응답 interceptor 한 곳에서 처리한다.
  - 오류 문장은 오류 문장 함수 한 곳이 번역 키로 고른다. 서버의 오류 문구로 분기하지 않는다.
  - 조회 주기 같은 숫자와 링크 주소는 설정 상수 한 곳에만 적는다.
  - 공용 코드는 features 와 app 을 import 하지 않는다. 토큰은 `localStorage` 에 저장하지 않는다.

## 공용으로 내리는 기준

- 지금 두 곳 이상(feature 둘, 또는 feature 와 라우트 화면)이 실제로 쓴다. "나중에 쓸 것 같다"는 해당하지 않는다.
- 업무를 모른다. 업무 판단(예: 게시글을 지울 수 있는가)이 섞여 있으면 그 feature 에 남긴다.
- 비슷한 코드 두 개가 서로 다른 방향으로 바뀌고 있으면 합치지 않는다.

## 맡는 파일

### `src/lib/api-client.ts`

모든 요청이 지나는 창구 하나다.  
HTTP 라이브러리의 인스턴스 하나가 주소 만들기, 인증 쿠키, 로그인 만료 처리를 맡는다.

출처: [axios 인스턴스][axios-instance], [axios Interceptors][axios-interceptors]

```ts
// src/lib/api-client.ts: 모든 요청이 지나는 단일 창구
export const apiClient: AxiosInstance = axios.create({
  baseURL: "/api",
  withCredentials: true,
});

apiClient.interceptors.response.use(
  function (response) {
    return response;
  },
  function (error: AxiosError) {
    if (error.response && error.response.status === 401) {
      window.location.assign("/login");
    }
    return Promise.reject(error);
  },
);
```

- 본문은 HTTP 라이브러리에 맡긴다. 객체나 `FormData` 를 그대로 넘기고, `JSON.stringify` 나 `Content-Type` 을 직접 쓰지 않는다.
- 기능마다 오류 클래스나 이 창구를 감싸는 요청 함수를 만들지 않는다. 위 계층이 받는 요청 오류는 창구가 던진 한 종류뿐이다.
- interceptor 는 실패를 기본값이나 다른 곳의 응답으로 메우지 않고 다시 던진다.
  실패를 다른 값으로 메우는 일은 업무 판단이다.
  창구 안에 숨으면 아무도 알아보지 못한다.
  필요하면 hook 이나 화면이 드러나게 처리한다.

### `src/lib/query-client.ts`

서버 캐시 client 하나를 만든다.  
전역 Provider 와 라우터 loader 가 함께 쓴다.

출처: [TanStack Query `QueryClient`][query-client]

```ts
// src/lib/query-client.ts: 서버 캐시 client 는 앱 전체에 하나다. 라우터 loader 도 이 client 를 쓴다
export const queryClient: QueryClient = new QueryClient();
```

- 원인을 모르는 요청 오류의 로그(`console.error`)는 이 client 가 남긴다.
  남기는 자리는 `queryCache` 와 `mutationCache` 의 `onError` 한 곳이다.
  화면과 hook 은 같은 오류를 다시 남기지 않는다.
  서버 캐시를 거치지 않고 직접 `await` 한 요청만 그 `catch` 에서 로그를 남긴다.

### `src/lib/auth.ts`

현재 사용자를 조회하는 옵션(`currentUserOptions`)과, 라우터 loader 가 부르는 `requireAuth` 를 둔다.

출처: [React Router `redirect`][redirect]

```ts
// src/lib/auth.ts: 로그인하지 않았으면 화면을 그리기 전에 로그인 화면으로 보낸다
export async function requireAuth(): Promise<CurrentUser | Response> {
  // 캐시에 있으면 그 값을, 없으면 요청해서 받는다. 로그인하지 않았으면 서버가 null 을 보낸다
  const user: CurrentUser | null = await queryClient.ensureQueryData(currentUserOptions());
  if (!user) {
    return redirect("/login");
  }
  return user;
}
```

- 로그인 토큰은 JavaScript 가 읽지 못하는 `HttpOnly` 쿠키에 있다고 본다.
  토큰을 `localStorage` 나 앱 상태에 저장하지 않는다.
  저장소에 둔 토큰은 XSS 공격으로 도둑맞는다.
- 이 파일의 로그인 확인은 어떤 화면을 보여 줄지 고르는 일이다. 자원은 서버가 지킨다. 화면에서 막았다고 서버의 권한 검사를 빼지 않는다.

### `src/lib/error-message.ts`

요청 오류를 받아서 화면에 보일 번역 키를 고르는 함수다.

출처: [axios 오류 처리][axios-errors]

```ts
// src/lib/error-message.ts: 요청 오류에 맞는 번역 키를 고른다. 오류 객체의 message 는 화면에 쓰지 않는다
export function errorMessageKey(error: Error): string {
  if (!isAxiosError(error)) {
    return "error.unknown";
  }
  // 응답이 없으면 서버에 닿지 못한 것이다
  if (!error.response) {
    return "error.network";
  }
  if (error.response.status === 403) {
    return "error.forbidden";
  }
  return "error.server";
}
```

```tsx
// 피할 형태 - 화면마다 상태 코드로 문장을 고르고, 서버 영어 문구를 그대로 보여 준다
{remove.isError && isAxiosError(remove.error) && remove.error.response?.status === 404
  ? <p>{t("posts.notFound")}</p>
  : <p>{remove.error?.message}</p>}
```

- 서버가 오류 본문에 오류 코드를 담아 보내면, 이 함수는 오류 코드 키, 상태 코드 키, 기본 키 순으로 고른다. 응답이 없으면 네트워크 키를 고른다.
- 서버의 오류 문구로 분기하지 않는다(`message.includes("already exists")`).   
  더 자세한 문장이 필요하면 서버가 오류 코드를 붙이고 번역 키를 더한다.
- 오류 본문이 늘 정해 둔 모양으로 오지는 않는다.
  예를 들어 프록시가 HTML 오류 화면을 보내면 본문은 문자열이다.   
  그래서 본문의 필드를 읽으려면 먼저 모양을 확인한다.
  이 확인은 창구나 이 함수 중 한 곳에서만 한다.

### `src/config`

조회 주기 같은 숫자 상수, 환경 변수, 경로 상수를 둔다.

```ts
// src/config/refresh-interval.ts: 조회 주기 숫자는 여기에만 적는다
export const REFRESH_INTERVAL_MS = {
  posts: 30_000,
} as const;
```

```ts
// src/config/paths.ts: 링크 주소는 여기에만 적는다. 라우터의 path 와 같은 모양이다
export const paths = {
  posts: (): string => "/posts",
  post: (postId: string): string => `/posts/${encodeURIComponent(postId)}`,
} as const;
```

- API 주소는 이 폴더에 모으지 않는다. 주소는 그 요청을 보내는 요청 파일에 적는다.

### `src/types`

두 기능 이상이 쓰는 타입을 둔다.  
한 기능만 쓰면 그 기능의 `types.ts` 에 둔다.

- 서버 스키마로 만든 생성 타입(예: OpenAPI)이 있으면 이 폴더에 두고 그대로 쓴다.   
  같은 필드를 손으로 다시 적은 타입을 두지 않는다.   
  손으로 적은 타입은 서버가 바뀌어도 타입 검사가 알려 주지 않는다.
- 생성 타입이 너무 넓을 때가 있다(값이 몇 개로 정해졌는데 `string` 인 경우). 이때는 프론트에서 타입을 다시 적지 않고 서버 스키마를 고친다.
- 파일 이름은 담은 대상으로 짓는다. `types/index.ts`, `utils/helpers.ts` 같은 모음 파일을 만들지 않는다.

## 맡는 일

- HTTP 라이브러리 인스턴스는 하나만 만든다. 요청 함수는 모두 이 인스턴스를 import 한다.
- 로그인 만료(401)는 HTTP 창구의 응답 interceptor 한 곳에서 처리한다. 화면마다 다시 만들지 않는다.
- 서버 캐시 client 는 이 파일 하나에서만 만든다.
- 상태 코드에 따라 문장이 달라야 하면 오류 문장 함수 한 곳이 번역 키를 고른다.
  화면은 그 키를 `t` 에 넘긴다.
  상태 코드와 상관없이 문장이 하나면 화면이 번역 키를 직접 적는다.
- 조회 주기 같은 숫자와 링크 주소는 설정 상수 한 곳에만 적는다. 요청 파일과 컴포넌트는 그 상수를 가져다 쓴다.
- 브라우저 저장소(`localStorage` 등)를 쓰면 읽기와 쓰기를 lib 의 접근 함수 한 곳에 모은다.
  저장소가 막히거나 가득 차서 나는 예외를 어떻게 다룰지도 그 한 곳에서 정한다.
- 저장소 키에는 버전을 붙이고(`settings:v1`), 필요한 필드만 저장한다. 토큰과 개인정보는 저장하지 않는다.

## 모르는 것

- 업무 기능. lib 과 설정은 features 와 app 을 import 하지 않는다.
- 화면 문장. HTTP 창구는 오류를 알림 문장으로 바꾸지 않는다. 문장은 화면이 고른다.

## 위아래와 잇는 자리

- 위: features 의 `api/` 파일이 HTTP 창구를 부른다.
  app 의 전역 Provider 는 서버 캐시 client 를, app 의 라우터는 로그인 확인 함수를 부른다.
- 아래: 없다. 라이브러리만 import 한다.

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

## 판단 기준

| 상황                                        | 이렇게 한다                                      | 이렇게 하지 않는다                                |
|---------------------------------------------|--------------------------------------------------|---------------------------------------------------|
| 두 곳 이상이 실제로 쓰고 업무를 모른다      | 공용 코드로 내린다                               | 각 기능에 복사해 둔다                             |
| 지금 한 곳만 쓴다                           | 쓰는 곳에 둔다                                   | "나중에 쓸 것 같아서" 공용으로 내린다             |
| 업무 판단(지울 수 있는가 등)이 섞였다       | 그 feature 에 남긴다                             | 공용 코드에 업무 낱말 분기를 넣는다               |
| 비슷한 두 코드가 서로 다른 방향으로 바뀐다  | 합치지 않는다                                    | 옵션 prop 을 늘려 하나로 합친다                   |
| 라이브러리 설정(HTTP, 서버 캐시)이 필요하다 | lib 파일 하나에서 한 번 만든다                   | 쓰는 곳마다 인스턴스를 만든다                     |
| 로그인 만료(401)를 처리해야 한다            | HTTP 창구의 응답 interceptor 한 곳에서 처리한다  | 화면마다 상태 코드를 확인한다                     |
| 오류를 사용자 문장으로 바꿔야 한다          | 오류 문장 함수 한 곳이 번역 키를 고른다          | 화면마다 상태 코드로 분기하거나 `message` 를 쓴다 |
| 숫자 설정이나 링크 주소를 쓴다              | 설정 폴더의 상수 한 곳에 적는다                  | 쓰는 곳에 숫자와 문자열을 직접 적는다             |
| 타입을 두 기능 이상이 쓴다                  | 공용 타입 폴더에 둔다                            | 한 기능의 `types.ts` 를 다른 기능이 import 한다   |
| 라이브러리 설정 옵션을 적는다               | 기본값과 다른 옵션만 적는다                      | 기본값과 같은 옵션도 적어 둔다                    |
| 새 라이브러리가 필요해 보인다               | 라이선스와 취약점을 확인해 사용자 승인 뒤 들인다 | 바로 설치한다                                     |

## 작업 순서

### 쓰기 전

1. 공용으로 내릴 코드를 쓰는 곳을 모두 검색해 센다. 완료 기준: 실제로 쓰는 곳이 두 곳 이상이다. 한 곳뿐이면 여기서 멈추고 쓰는 곳에 둔다.
2. 그 코드에 업무 판단이 섞였는지 본다. 완료 기준: 업무 낱말 없이 이름과 props 를 지을 수 있다.

### 쓰는 순서

1. 위 「맡는 파일」에서 둘 파일을 고르고 그 자리에 쓴다.
2. 쓰던 곳을 새 자리를 import 하도록 바꾸고, 남은 복사본을 지운다.
3. 업무 값이 필요하면 props 나 인자로 받는다.
4. 분기가 있는 함수에는 테스트를 하나 둔다.

완료 기준: 같은 코드가 저장소에 한 곳에만 있다.

### 끝내기 전

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
# 요청이 HTTP 창구 밖에서 나가지 않는지
grep -rnE '\bfetch\(|from "axios"' src --include='*.ts' --include='*.tsx' | grep -v 'src/lib/api-client.ts'
# 공용 코드가 features 와 app 을 import 하지 않는지
grep -rnE 'from "@/(features|app)/' src/components src/config src/hooks src/lib src/stores src/types src/utils
# 화면과 요청 파일이 상태 코드로 직접 분기하지 않는지
grep -rnE 'status === (401|403|404)' src --include='*.ts' --include='*.tsx' \
  | grep -vE 'src/lib/api-client.ts|src/lib/error-message.ts|\.test\.'
```

- 세 명령 모두 아무것도 출력하지 않아야 한다. 첫 명령에서 나온 줄은 HTTP 창구를 쓰도록 고치거나, 그럴 수 없는 이유(API 가 아닌 요청 등)를 주석으로 적는다.
- HTTP 라이브러리가 axios 가 아니면 첫 명령의 `from "axios"` 를 그 라이브러리 이름으로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                               | 어긋나는 규칙                                        |
|--------------------------------------------------------------------|------------------------------------------------------|
| 공용 폴더의 파일이 `@/features/` 나 `@/app/` 을 import 한다        | 공용 코드는 위 계층을 모른다                         |
| HTTP 라이브러리 인스턴스를 만드는 곳이 둘 이상이다                 | HTTP 창구는 하나다                                   |
| 화면이나 요청 파일에 `status === 401` 이 있다                      | 401 은 interceptor 한 곳에서 처리한다                |
| 화면마다 상태 코드로 오류 문장을 고른다                            | 오류 문장은 오류 문장 함수가 고른다                  |
| `refetchInterval: 30000` 처럼 숫자를 직접 적었다                   | 숫자 설정은 설정 상수 한 곳에 적는다                 |
| `JSON.stringify` 나 `Content-Type` 을 직접 적어 요청 본문을 만든다 | 본문은 HTTP 라이브러리에 맡긴다                      |
| 서버 오류 문구로 분기한다(`message.includes(...)`)                 | 오류 문장은 오류 코드 키, 상태 코드 키 순으로 고른다 |
| 화면이나 hook 이 요청 오류를 `console.error` 로 다시 남긴다        | 요청 오류 로그는 서버 캐시 client 한 곳에서 남긴다   |
| 토큰을 `localStorage` 에 저장한다                                  | 토큰은 `HttpOnly` 쿠키에 둔다                        |
| `localStorage` 를 접근 함수 밖에서 바로 읽거나 쓴다                | 저장소 접근은 lib 의 접근 함수 한 곳에서 한다        |
| 생성 타입과 같은 필드를 손으로 다시 적은 타입이 있다               | 생성 타입을 그대로 쓴다                              |

[axios-instance]: https://axios-http.com/docs/instance
[axios-interceptors]: https://axios-http.com/docs/interceptors
[query-client]: https://tanstack.com/query/latest/docs/reference/QueryClient
[redirect]: https://reactrouter.com/api/utils/redirect
[axios-errors]: https://axios-http.com/docs/handling_errors
