---
name: layer-app-main-web
description: >-
  앱 진입의 작성 규칙.
  앱 진입 파일, 앱 컴포넌트 파일, 전역 Provider 가 무엇을 하고 무엇을 두지 않는지 정한다.
  앱 시작, 전역 스타일과 글꼴, 전역 Provider, StrictMode 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "provider 추가", "전역 설정", "StrictMode" 요청에도 사용한다.
applies-to: [react-web]
---

# 진입

`#root` 에 React 를 붙이고, 모든 화면이 쓰는 설정(전역 스타일, 번역, 서버 캐시, 테마)을 한 번 깐다.  
app 계층(`src/app`)의 맨 앞이다. app 은 features 와 공용 코드를 import 하고, 아무도 app 을 import 하지 않는다.

## 한눈에

- 맡는 파일: `src/main.tsx`, `src/app/app.tsx`, `src/app/provider.tsx`.
- 하는 일: `#root` 에 React 를 붙이고, 모든 화면이 쓰는 전역 설정(스타일, 번역, 서버 캐시, 테마)을 한 번 깐다.
- 꼭 지킬 것:
  - 세 파일 모두 `@/features/` 를 import 하지 않는다. 주소, 로그인 확인, 오류 경계는 라우터가 맡는다.
  - 한 기능이나 한 화면만 쓰는 Provider 는 전역 Provider 에 두지 않는다. 서버 데이터는 Context 에 담지 않는다.
  - 서버 캐시 client 는 `src/lib/query-client.ts` 에서 한 번만 만든다. 진입 파일이나 Provider 안에서 만들지 않는다.
  - 앱을 켤 때 한 번만 할 초기화는 설정 모듈의 최상위에 둔다. 컴포넌트의 `useEffect(..., [])` 에 두지 않는다.

## 맡는 파일

이 스킬은 아래 파일 세 개를 맡는다.

### `src/main.tsx`

앱이 시작하는 파일이다. 아래 일을 차례로 한다.

1. 전역 스타일과 번역 설정을 `App` 보다 먼저 import 한다.
2. `#root` 에 `createRoot` 로 React 를 붙인다.
   - 출처: [React `createRoot`][createRoot]
3. `StrictMode` 로 감싼 `App` 을 그린다.
   - 출처: [React `StrictMode`][strict]

화면과 Provider 는 여기서 만들지 않는다.

```tsx
// src/main.tsx: import 만으로 동작하는 전역 설정을 앱보다 먼저 불러온다
import "./styles.css";
import "./i18n";
import { type JSX, StrictMode } from "react";
import { createRoot, type Root } from "react-dom/client";
import { App } from "./app/app";

// #root 는 늘 있어 null 을 뺀다
const rootElement: HTMLElement = document.getElementById("root") as HTMLElement;
const reactRoot: Root = createRoot(rootElement);
const root: JSX.Element = (
  <StrictMode>
    <App />
  </StrictMode>
);

reactRoot.render(root);
```

### `src/app/app.tsx`

- `AppProvider` 안에 `src/app/router.tsx` 의 `router` 를 `RouterProvider` 로 그린다. 다른 값은 넘기지 않는다.
  - 출처: [React Router 설치][router]

```tsx
// src/app/app.tsx: 전역 Provider 안에 라우터 하나를 넣는다
import { type JSX } from "react";
import { RouterProvider } from "react-router/dom";

import { AppProvider } from "./provider";
import { router } from "./router";

export function App(): JSX.Element {
  return (
    <AppProvider>
      <RouterProvider router={router} />
    </AppProvider>
  );
}
```

### `src/app/provider.tsx`

앱 전체를 감싸는 설정을 한곳에 모은다. 몇 개를 두는지는 정하지 않는다. 프로젝트마다 다르다.

- 아래 두 질문에 모두 "예"인 것을 여기에 둔다.
  - 모든 화면이 그 값을 읽거나, 화면이 바뀌어도 하나로 이어져야 하는가?
  - 업무 기능을 모르는가?
- 흔히 두는 것: 서버 캐시(`QueryClientProvider`), 테마, 번역, 알림 창(toast), 아이콘 기본값.
  알림 창처럼 Provider 가 아니어도 모든 화면에 한 번만 그려야 하는 UI 는 여기에 함께 둔다.
- 한 기능이나 한 화면만 쓰는 Provider 는 여기에 두지 않고 그 기능 안에 둔다. 여기에 두면 그 값이 바뀔 때마다
  모든 화면이 다시 그려진다.
- 로그인 확인과 오류 경계는 여기에 두지 않는다. 주소마다 다르게 정해야 해서 라우터가 맡는다.
- 감쌀 때는 값을 읽는 쪽을 안쪽에 둔다. 알림 창이 테마 색을 읽으면 알림 창을 `ThemeProvider` 안에 둔다.

출처: [TanStack Query 시작하기][query]

```tsx
// src/app/provider.tsx: 모양만 보이는 예시다. 실제 목록은 프로젝트에 맞춘다
import { QueryClientProvider } from "@tanstack/react-query";
import { type JSX, type ReactNode } from "react";

import { Notifications } from "@/components/ui/notifications";
import { queryClient } from "@/lib/query-client";
import { ThemeProvider } from "@/stores/theme";

export function AppProvider({ children }: { children: ReactNode }): JSX.Element {
  return (
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
        {children}
        <Notifications />
      </QueryClientProvider>
    </ThemeProvider>
  );
}
```

### 전역 Provider 를 만들 때 (Context)

전역 Provider 는 대개 React Context 로 만든다. Context 는 값을 아래로 넘기는 통로일 뿐이다. 상태를 들고 바꾸는 일은 하지 않는다.  
상태는 Provider 컴포넌트의 `useState` 가 갖고, Context 는 그 값을 아래에 넘기기만 한다.

- 서버 데이터는 Context 에 담지 않는다. 서버 캐시(`useQuery`)에서 읽는다. 담으면 같은 데이터가 두 곳에 생긴다.
- Context 값이 바뀌면 그 Context 를 읽는 컴포넌트가 모두 다시 렌더된다. 값의 일부만 골라 읽을 수 없다.  
  그래서 전역 Provider 에는 드물게 바뀌는 값(테마, 언어)만 둔다. 자주 바뀌는 값은 그 값을 쓰는 화면 가까이에 둔다.
- Provider 는 화면을 `children` 으로 받는다. Provider 가 화면을 직접 그리면, 상태가 바뀔 때 앱 전체가 다시 렌더된다.  
  `children` 으로 받으면 Context 를 읽는 컴포넌트만 다시 렌더된다.
- `value` 에 렌더마다 새 객체를 넘기지 않는다. 안의 값이 바뀔 때만 새 객체가 되게 `useMemo` 로 묶는다.
- 함께 바뀌지 않는 값은 Context 를 나눈다. 예: 자주 바뀌는 상태와, 바뀌지 않는 변경 함수(`setState`).
- `createContext` 의 기본값은 `null` 로 둔다. 값을 읽는 hook 은 Provider 밖에서 불리면 오류를 낸다.  
  기본값으로 조용히 동작하면 Provider 를 빠뜨린 실수가 드러나지 않는다.

출처: [React Context 주의글][context-caution], [React `useContext`][use-context].

```tsx
// src/stores/theme.tsx: 화면은 children 으로 받고, value 는 바뀔 때만 새 객체로 만든다
const ThemeContext: Context<ThemeValue | null> = createContext<ThemeValue | null>(null);

export function ThemeProvider({ children }: { children: ReactNode }): JSX.Element {
  const [theme, setTheme] = useState<Theme>(Theme.Light);
  const value: ThemeValue = useMemo((): ThemeValue => ({ theme: theme, setTheme: setTheme }), [theme]);
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme(): ThemeValue {
  const value: ThemeValue | null = useContext(ThemeContext);
  if (value === null) {
    throw new Error("useTheme 은 ThemeProvider 안에서만 부른다");
  }
  return value;
}
```

### 브라우저 저장소에 남기는 앱 설정

테마, 글자 크기처럼 브라우저 저장소에 남기고 앱 전체가 읽는 설정을 만드는 모양이다.

- 설정 하나에 `src/stores/` 의 hook 하나를 둔다. 그 hook 이 저장소 키, 기본값, 읽기, 저장을 모두 맡는다.  
  전역 Provider 는 그 hook 들의 결과를 모아 Context 로 넘기기만 한다.
- 이 hook 은 Provider 안에서만 부른다. 밖에서 부르면 Context 와 따로 노는 두 번째 상태가 생긴다.  
  그래서 이 hook 은 `src/hooks/` 가 아니라 `src/stores/` 에 둔다. `src/hooks/` 에 두면 아무 데서나 불러도 되어 보인다.
- 저장된 값은 `useState` 의 초기값 함수에서 읽는다. 값이 없으면 그 함수가 기본값을 돌려준다.  
  렌더마다 저장소를 읽지 않는다.
- 값을 바꾸는 함수가 상태를 바꿀 때 저장도 함께 한다. 처음 열 때 저장하는 `useEffect` 를 두지 않는다.

## 모르는 것

- 업무 기능. 세 파일 모두 `@/features/` 를 import 하지 않는다.
- 주소와 화면 목록, 로그인 확인, 오류 경계. 모두 라우터가 맡는다.

## 위아래와 잇는 자리

- 아래: `src/app/app.tsx` 가 `src/app/router.tsx` 의 `router` 를 그린다.
- 옆: 서버 캐시 client 는 `src/lib/query-client.ts` 가 모듈 수준에서 한 번 만든다. `src/app/provider.tsx` 는 그
  client 를 받아 쓴다.
  - 출처: [TanStack Query 시작하기][query]

## StrictMode

- `StrictMode` 는 `src/main.tsx` 한 곳에서 앱 전체를 감싼다. 화면이나 라우트마다 따로 감싸지 않는다.
  - 출처: [React `StrictMode`][strict]

개발 모드에서만 아래를 한 번 더 하고, 운영 빌드에는 영향이 없다.

- 컴포넌트 함수, `useState`/`useMemo`/`useReducer` 의 초기화 함수, 상태 갱신 함수를 두 번 부른다.
- 화면에 붙인 직후 effect 를 정리하고 다시 실행한다(붙이기 -> 떼기 -> 붙이기).
- ref 콜백을 정리하고 다시 부른다.

출처: [React `StrictMode`][strict]

두 번 돌아 결과가 달라지면 코드가 순수하지 않거나 정리 함수가 빠진 것이다. 원인을 고친다.

- 운영 빌드에서만 나는 문제와 import 방향은 `StrictMode` 가 잡지 않는다. 빌드와 lint 로 확인한다.
- 로그가 두 번 찍히거나 요청이 두 번 보여도 `StrictMode` 를 끄지 않는다. 끄려면 먼저 사용자에게 묻는다.
- 두 번째 실행을 막는 표시(`useRef` 로 "이미 돌았다" 기록 등)를 두지 않는다.
  - 출처: [React Effects][effects]

## 라이브러리는 공식 문서 모양으로 쓴다

라이브러리를 부르는 코드는 그 라이브러리 공식 문서의 예제 모양을 따른다.  
문서에 없는 래퍼, 상수, 요청 함수 층을 만들지 않는다.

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

- 서버 캐시 client 를 진입 파일이나 Provider 안에서 새로 만들지 않는다. 렌더 중에 만들면 렌더할 때마다 새로
  생긴다. `StrictMode` 에서는 두 번 생긴다.
  - 출처: [React `StrictMode`][strict]

```tsx
// 피할 형태 - 화면마다 캐시를 새로 만들어 같은 데이터를 화면마다 다시 받는다
export function ReportPage(): JSX.Element {
  const client = new QueryClient();
  return <QueryClientProvider client={client}>...</QueryClientProvider>;
}
```

- 앱을 켤 때 한 번만 할 초기화(번역, 오류 추적 도구 등)는 그 설정 모듈의 최상위에 둔다.  
  `src/main.tsx` 는 그 모듈을 import 한다. 컴포넌트의 `useEffect(..., [])` 에 두지 않는다.  
  컴포넌트는 다시 붙을 수 있다. `StrictMode` 에서는 effect 가 두 번 돈다.
  - 출처: [React 앱 초기화하기][init-app]
- 전역 스타일 파일에는 모든 화면이 함께 쓰는 것만 둔다: 색, 글꼴, 간격 변수, 리셋, 테마별 변수, 글꼴 등록.  
  한 화면이나 한 컴포넌트만 쓰는 스타일은 두지 않는다.

## 작업 순서

1. 아래 「끝내기 전 검사」 명령을 실행한다.
2. diff 를 아래 「적발 신호」 표와 한 줄씩 대조한다. 걸린 줄은 고치거나, 남겨야 하는 이유를 주석으로 단다.
3. `npx tsc --noEmit`, `npx eslint src`, `npx vitest run` 을 실행한다.

완료 기준: 검사 명령이 모두 기대한 출력으로 끝났고, 오류와 경고 수가 고치기 전보다 늘지 않았다.

## 끝내기 전 검사

```bash
# 진입 파일과 전역 Provider 가 업무 기능을 import 하지 않는지
grep -nE 'from "@/features/' src/main.tsx src/app/app.tsx src/app/provider.tsx
# 서버 캐시 client 를 만드는 곳이 하나인지 (1줄이어야 한다)
grep -rn 'new QueryClient(' src --include='*.ts' --include='*.tsx' | grep -v '\.test\.'
```

- 첫 명령은 아무것도 출력하지 않아야 한다.
- 서버 캐시 라이브러리가 TanStack Query 가 아니면 셋째 명령의 `new QueryClient(` 를 그 라이브러리의 생성 함수로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                        | 어긋나는 규칙                     |
|-------------------------------------------------------------|-----------------------------------|
| 진입 파일이나 전역 Provider 가 `@/features/` 를 import 한다 | 진입은 업무 기능을 모른다         |
| `new QueryClient(` 가 테스트 밖에서 두 곳 이상 나온다       | 서버 캐시 client 는 하나다        |
| 전역 Provider 의 `value` 에 렌더마다 새 객체를 넘긴다       | value 는 바뀔 때만 새로 만든다    |
| 전역 Provider 가 서버 데이터를 Context 에 담는다            | 서버 데이터는 서버 캐시에 둔다    |
| 컴포넌트의 `useEffect(..., [])` 에서 앱 전체를 초기화한다   | 앱 초기화는 모듈 최상위에서 한 번 |
| 앱 설정 hook 이 처음 열 때 저장하는 `useEffect` 를 둔다     | 저장은 값을 바꾸는 함수 안에서    |

[createRoot]: https://react.dev/reference/react-dom/client/createRoot
[effects]: https://react.dev/learn/synchronizing-with-effects
[strict]: https://react.dev/reference/react/StrictMode
[init-app]: https://react.dev/learn/you-might-not-need-an-effect#initializing-the-application
[router]: https://reactrouter.com/start/data/installation
[query]: https://tanstack.com/query/latest/docs/framework/react/quick-start
[use-context]: https://react.dev/reference/react/useContext
[context-caution]: https://velog.io/@rla0591/React-Context%EB%A5%BC-%EB%8C%80%EC%B6%A9-%EC%95%8C%EA%B3%A0-%EC%82%AC%EC%9A%A9%ED%95%98%EB%8A%94-%EC%82%AC%EB%9E%8C%EB%93%A4%EC%9D%84-%EC%9C%84%ED%95%9C-%EC%A3%BC%EC%9D%98%EA%B8%80
