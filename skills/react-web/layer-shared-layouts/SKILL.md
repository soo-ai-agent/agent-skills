---
name: layer-shared-layouts
description: >-
  공용 레이아웃과 오류 화면의 작성 규칙. 앱 셸, route 오류 화면, 화면 틀처럼 업무를 모르는 화면 조각이 무엇을
  맡고 무엇을 모르는지 정한다. 이 파일들과 공용 컴포넌트를 쓰거나 고치거나 리뷰할 때 사용한다. "레이아웃 추가",
  "오류 화면", "공통 컴포넌트", "공용으로 뺄까" 요청에도 사용한다.
applies-to: [react-web]
---

# 레이아웃과 오류 화면

업무를 모르는 화면 조각을 둔다. 사이드바와 본문 자리를 가진 앱 셸, route 가 실패했을 때 그리는 오류 화면, 본문
여백을 맞추는 화면 틀이다.

공용 코드(`src/components src/config src/hooks src/lib src/stores src/types src/utils`)의 한 부분이다. app 과
features 를 뺀 `src/` 의 폴더들이고, import 흐름 `공용 코드 -> features -> app` 의 맨 아래다. 공용 코드는
features 와 app 을 import 하지 않는다. 필요한 값은 인자나 props 로 받는다.

## 한눈에

- 맡는 파일: 앱 셸 `app-layout.tsx`, 오류 화면 `error-boundaries.tsx`, 화면 틀 `PageContainer`
- 하는 일: 업무를 모르는 화면 조각(사이드바와 본문 자리, route 오류 화면, 본문 여백과 폭)을 그린다.
- 꼭 지킬 것:
  - `<main>` 은 앱 셸 한 곳에만 둔다.
  - 오류 화면은 번역 문장만 보여 준다. 오류 객체의 `message` 를 그리지 않는다.
  - 레이아웃은 안쪽 화면의 상태를 모른다. 위젯 전용 Provider 나 조회의 로딩, 실패를 두지 않는다.
  - 메뉴 이름과 주소는 메뉴 설정 한 곳에 둔다.
  - 공용 코드는 features 와 app 을 import 하지 않는다. 필요한 값은 props 나 인자로 받는다.

## 공용으로 내리는 기준

- 지금 두 곳 이상(feature 둘, 또는 feature 와 라우트 화면)이 실제로 쓴다. "나중에 쓸 것 같다"는 해당하지 않는다.
- 업무를 모른다. 업무 판단(예: 게시글을 지울 수 있는가)이 섞여 있으면 그 feature 에 남긴다.
- 비슷한 코드 두 개가 서로 다른 방향으로 바뀌고 있으면 합치지 않는다.

## 맡는 파일

### `src/components/layouts/app-layout.tsx`

앱 셸은 사이드바와 본문 자리를 그린다. 본문 자리는 `<main>` 하나로 감싸고 그 안에 `<Outlet />` 을 둔다.

출처: [React Router `Outlet`][outlet]

```tsx
// src/components/layouts/app-layout.tsx: 본문 자리 <main> 은 여기 하나뿐이다
import { type JSX } from "react";
import { Outlet } from "react-router";

import { Sidebar } from "@/components/layouts/sidebar";
import styles from "./app-layout.module.css";

export function AppLayout(): JSX.Element {
  return (
    <div className={styles.shell}>
      <Sidebar />
      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}
```

- 사이드바의 메뉴 묶음은 `<nav>` 로 그린다. 지금 화면의 메뉴 링크에는 `aria-current="page"` 가 붙어야 한다.
  React Router 의 `NavLink` 는 이 값을 스스로 단다.
  - 출처: [React Router `NavLink`][navlink]
- 메뉴 이름과 주소는 메뉴 설정 한 곳에 둔다. breadcrumb 처럼 메뉴 이름을 보여 주는 곳도 그 설정을 읽는다.
  메뉴를 못 찾는 화면이 생기면 이름을 넘기는 예외 prop 을 더하지 않고, 그 메뉴를 설정에 더한다.

### `src/components/errors/error-boundaries.tsx`

route 의 `ErrorBoundary` 에 거는 오류 화면이다. 최상위용과 앱 셸 안쪽용을 따로 둔다.

출처: [React Router Error Boundaries][error-boundary]

```tsx
// src/components/errors/error-boundaries.tsx: route 의 ErrorBoundary 는 useRouteError 로 오류를 읽는다
import { type JSX } from "react";
import { isRouteErrorResponse, useRouteError } from "react-router";
import { useTranslation } from "react-i18next";

// 앱 셸 안쪽 route 묶음에 건다. 사이드바는 남고 본문 자리에만 그려진다
export function PageErrorBoundary(): JSX.Element {
  const { t } = useTranslation();
  const error = useRouteError();
  if (isRouteErrorResponse(error) && error.status === 404) {
    return <p role="alert">{t("error.notFound")}</p>;
  }
  return <p role="alert">{t("error.page")}</p>;
}

// 최상위 route 에 건다. 앱 셸까지 실패했으므로 새로 고침 말고는 할 수 있는 일이 없다
export function RootErrorBoundary(): JSX.Element {
  const { t } = useTranslation();
  return (
    <section role="alert">
      <h1>{t("error.app")}</h1>
      <button type="button" onClick={() => window.location.reload()}>
        {t("common.reload")}
      </button>
    </section>
  );
}
```

```tsx
// src/components/errors/error-boundaries.test.tsx: 오류 message 대신 번역 문장이 그려지는지 본다
// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { type JSX } from "react";
// 테스트는 RouterProvider 도 "react-router" 에서 가져온다. "react-router/dom" 에서 가져오면 vitest 에서 useRouteError 가 라우터를 찾지 못한다
import { createMemoryRouter, RouterProvider } from "react-router";
import { expect, it } from "vitest";

import { PageErrorBoundary } from "./error-boundaries";

function BrokenRoute(): JSX.Element {
  throw new Error("서버 내부 문구");
}

it("화면이 실패하면 오류 message 대신 번역 문장을 그린다", async () => {
  const router = createMemoryRouter([{ path: "/", Component: BrokenRoute, ErrorBoundary: PageErrorBoundary }]);
  render(<RouterProvider router={router} />);

  expect(await screen.findByText("error.page")).toBeTruthy();
  expect(screen.queryByText("서버 내부 문구")).toBeNull();
});
```

```tsx
// 피할 형태 - 오류 객체의 message 를 그대로 보여 준다. 서버 내부 문구나 영어 문장이 사용자에게 보인다
export function PageErrorBoundary(): JSX.Element {
  const error = useRouteError();
  return <p>{error instanceof Error ? error.message : "Error"}</p>;
}
```

### `PageContainer`

라우트 화면이 본문을 감쌀 때 쓰는 틀이다. 여백과 폭을 맞춘다.

- 화면 틀은 폭과 여백만 맞추므로 `<div>` 로 그린다. 태그는 스타일이 아니라 그 요소의 뜻으로 고른다.
- 안에 그릴 것은 `children` 으로 받는다. 화면마다 다른 조각을 props 로 하나씩 늘리지 않는다.
- 여러 화면이 함께 쓰는 본문 틀은 라우트 화면 폴더가 아니라 `src/components/layouts/` 에 둔다.

## 맡는 일

- `<main>` 은 앱 셸 한 곳에만 둔다. 화면 틀이나 feature 컴포넌트는 `<main>` 을 그리지 않는다.
- 오류 화면은 번역 문장만 보여 준다. 오류 객체의 `message` 를 화면에 그대로 보여 주지 않는다.
- 레이아웃 컴포넌트는 그 안에 그려지는 화면의 상태를 모른다.
  - 격자, 카드 틀 같은 레이아웃에 안쪽 위젯 전용 Provider 나 상태를 두지 않는다. 위젯 하나의 설정은 그 위젯 안에
    둔다. 여러 위젯이 함께 쓸 값의 공통 부모가 레이아웃뿐이면, 어디에 둘지 사용자에게 먼저 묻는다.
  - 레이아웃은 안쪽 조회의 불러오는 중이나 실패를 대신 그리지 않는다. 틀 머리에서 안쪽 조회를 엿보려면 레이아웃이
    조회 목록을 따로 가져야 한다. 그 목록은 실제 조회와 어긋나게 된다.
- 앱 셸이 창 크기, 키보드 같은 전역 이벤트를 들으면 effect 의 정리 함수에서 리스너를 뗀다. 개발 중에는
  `StrictMode` 가 effect 를 다시 붙인다. 정리 함수가 빠지면 리스너가 두 개 붙는다.

## 모르는 것

- 주소와 route 구조. 어느 route 에 걸지는 라우터가 정한다.
- 업무 기능. 레이아웃과 오류 화면은 features 를 import 하지 않는다.

## 위아래와 잇는 자리

- 위: app 의 라우터가 앱 셸을 route 의 `Component` 로, 오류 화면을 `ErrorBoundary` 로 건다. 라우트 화면이 화면 틀로
  본문을 감싼다.
- 아래: 앱 셸의 `<Outlet />` 자리에 라우터가 고른 라우트 화면이 들어간다.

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

| 상황                                       | 이렇게 한다               | 이렇게 하지 않는다                      |
|--------------------------------------------|---------------------------|-----------------------------------------|
| 두 곳 이상이 실제로 쓰고 업무를 모른다     | 공용 코드로 내린다        | 각 기능에 복사해 둔다                   |
| 지금 한 곳만 쓴다                          | 쓰는 곳에 둔다            | "나중에 쓸 것 같아서" 공용으로 내린다   |
| 업무 판단(지울 수 있는가 등)이 섞였다      | 그 feature 에 남긴다      | 공용 코드에 업무 낱말 분기를 넣는다     |
| 비슷한 두 코드가 서로 다른 방향으로 바뀐다 | 합치지 않는다             | 옵션 prop 을 늘려 하나로 합친다         |
| 공용 컴포넌트에 업무 값이 필요하다         | props 나 인자로 받는다    | 공용 코드에서 features 를 import 한다   |
| 화면 틀에 화면마다 다른 조각이 들어간다    | `children` 으로 받는다    | 조각마다 props 를 늘린다                |
| 안쪽 위젯 여럿이 한 값을 같이 쓴다         | 둘 곳을 사용자에게 묻는다 | 레이아웃에 위젯 전용 Provider 를 씌운다 |

## 작업 순서

### 쓰기 전

1. 공용으로 내릴 코드를 쓰는 곳을 모두 검색해 센다.
   완료 기준: 실제로 쓰는 곳이 두 곳 이상이다. 한 곳뿐이면 여기서 멈추고 쓰는 곳에 둔다.
2. 그 코드에 업무 판단이 섞였는지 본다.
   완료 기준: 업무 낱말 없이 이름과 props 를 지을 수 있다.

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
# <main> 이 앱 셸 한 곳에만 있는지 (1줄이어야 한다)
grep -rn '<main' src --include='*.tsx' | grep -v '\.test\.'
# 오류 화면이 오류 message 를 보여 주지 않는지
grep -n '\.message' src/components/errors/error-boundaries.tsx
```

- 첫 명령은 `src/components/layouts/app-layout.tsx` 한 줄만, 둘째 명령은 아무것도 출력하지 않아야 한다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                                   | 어긋나는 규칙                      |
|------------------------------------------------------------------------|------------------------------------|
| 공용 폴더의 파일이 `@/features/` 나 `@/app/` 을 import 한다            | 공용 코드는 위 계층을 모른다       |
| 공용 컴포넌트의 이름이나 props 에 업무 낱말이 있다                     | 공용 코드는 업무를 모른다          |
| `<main` 이 앱 셸 밖에도 있다                                           | `<main>` 은 앱 셸 한 곳에만 둔다   |
| 오류 화면이 오류 객체의 `message` 를 그린다                            | 오류 화면은 번역 문장만 그린다     |
| 사이드바 메뉴가 `<nav>` 가 아니거나 현재 링크에 `aria-current` 가 없다 | 메뉴는 `<nav>`, 현재 링크를 알린다 |
| breadcrumb 나 제목이 메뉴 이름을 따로 적거나 이름 prop 을 받는다       | 메뉴 이름은 메뉴 설정 한 곳에 둔다 |
| 레이아웃이 안쪽 조회의 로딩, 실패를 그리거나 위젯 Provider 를 둔다     | 레이아웃은 안쪽 상태를 모른다      |
| TSX 에 `style` 속성, 이어 쓴 클래스 문자열, `cn()` 이 있다             | 스타일은 CSS 모듈 파일에 둔다      |

[outlet]: https://reactrouter.com/api/components/Outlet
[navlink]: https://reactrouter.com/api/components/NavLink
[error-boundary]: https://reactrouter.com/how-to/error-boundary
