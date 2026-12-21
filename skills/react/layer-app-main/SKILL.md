---
name: layer-app-main
description: >-
  React Native(Expo) 앱 진입의 작성 규칙.
  진입 파일(`index.ts`), `src/app` 의 provider 묶음, provider 설정 파일이 무엇을 하고 무엇을 두지 않는지 정한다.
  앱 시작, 전역 등록, 전역 provider, Context, 기기에 남기는 앱 설정, 글꼴, StrictMode 를 쓰거나 고치거나 리뷰할 때 사용한다.
  "provider 추가", "전역 설정", "앱 켤 때 한 번", "백그라운드 작업 등록", "QueryClient", "StrictMode" 요청에도 사용한다.
applies-to: [react-native]
---

# 앱 진입

진입 파일은 전역 범위의 등록을 하고 루트 컴포넌트를 등록한다.  
provider 묶음은 모든 화면이 쓰는 설정(서버 캐시, 안전 영역, 내비게이션)을 한 번 깐다.  
`src/app` 은 도메인과 공용 코드를 import 하고, 도메인과 공용 코드는 `src/app` 을 import 하지 않는다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-app-root** - `App.tsx` 와 용어, **code-conventions** - `src/app` 과 도메인 폴더

## 한눈에

- 맡는 파일: 진입 파일(`index.ts`), provider 묶음(`src/app/Providers.tsx`), provider 설정 파일(`src/app/providerConfig.ts`).
- 하는 일: 전역 범위의 등록을 하고, 루트 컴포넌트를 등록하고, 모든 화면이 쓰는 설정을 한 번 깐다.
- 꼭 지킬 것:
  - 진입 파일에는 import 와 전역 범위의 호출만 둔다.
  - provider 묶음과 provider 설정 파일은 도메인을 import 하지 않는다.
  - 한 도메인이나 한 화면만 쓰는 provider 는 provider 묶음에 두지 않는다.
  - 서버 데이터는 Context 에 담지 않는다.
  - 서버 캐시 client 는 provider 설정 파일에서 한 번만 만든다.
  - 앱을 켤 때 한 번만 돌아야 하는 초기화는 컴포넌트의 `useEffect(..., [])` 에 두지 않는다.

파일 이름은 예시이고, 적용한 저장소의 이름을 쓴다.  
루트 컴포넌트 파일 `App.tsx` 는 **layer-app-root** 스킬이 맡는다.

## 맡는 파일

### 진입 파일

`package.json` 의 `main` 이 가리키는 파일이다.  
아래 일을 차례로 한다.

1. import 만으로 동작하는 전역 설정 모듈을 가져온다(예: 번역 설정).
2. 전역 범위에서 해야 하는 등록을 부른다(예: 백그라운드 작업 정의).
3. `registerRootComponent` 로 루트 컴포넌트를 등록한다.

```ts
import { registerRootComponent } from "expo";
import App from "./App";
import { addBackgroundTask } from "./src/location/api/backgroundLocation";

addBackgroundTask();
registerRootComponent(App);
```

- 웹의 `#root` 와 `createRoot` 는 없고, `registerRootComponent` 가 넘겨받은 컴포넌트를 앱의 루트 뷰에 그리게 한다.
- `TaskManager.defineTask` 는 전역 범위에서 불러야 하고 컴포넌트 안에서는 부를 수 없다.
- 앱이 백그라운드에서 켜지면 JS 는 실행되지만 화면은 그려지지 않는다.
- 그래서 진입 파일의 전역 범위에는 화면 없이 돌아도 되는 것만 둔다.
- 진입 파일이 도메인에서 가져오는 것은 전역 범위에서 부를 등록 함수뿐이다.
- 컴포넌트, 훅, 태그, provider 는 진입 파일에 두지 않는다.

출처:

- [Expo `registerRootComponent`][expo-register]
- [Expo `TaskManager.defineTask`][expo-task-manager]

### provider 묶음

앱 전체를 감싸는 설정을 한곳에 모은다.  
몇 개를 두는지는 프로젝트마다 달라 정하지 않는다.

아래 두 질문에 모두 "예"인 것을 여기에 둔다.

- 모든 화면이 그 값을 읽거나, 화면이 바뀌어도 하나로 이어져야 하는가?
- 도메인을 모르는가?

```tsx
import type { ReactElement, ReactNode } from "react";
import { SafeAreaProvider } from "react-native-safe-area-context";
import { StatusBar } from "expo-status-bar";
import { NavigationContainer } from "@react-navigation/native";
import { QueryClientProvider } from "@tanstack/react-query";
import { navigationTheme, queryClient } from "./providerConfig";

export function Providers({ children }: { children: ReactNode }): ReactElement {
  return (
    <QueryClientProvider client={queryClient}>
      <SafeAreaProvider>
        <StatusBar style="light" />
        <NavigationContainer theme={navigationTheme}>{children}</NavigationContainer>
      </SafeAreaProvider>
    </QueryClientProvider>
  );
}
```

- 흔히 두는 것: 서버 캐시(`QueryClientProvider`), 안전 영역(`SafeAreaProvider`), 내비게이션(`NavigationContainer`), 테마.
- provider 가 아니어도 모든 화면에 한 번만 그려야 하는 것은 여기에 함께 둔다(예: `StatusBar`, 알림 창).
- 한 도메인이나 한 화면만 쓰는 provider 는 그 도메인 안에 둔다.
- 로그인 확인은 여기에 두지 않고, 화면 스택이 로그인 상태에 따라 화면을 다르게 정의한다.
- provider 묶음은 화면을 `children` 으로 받고, 화면 스택이나 시작 흐름을 직접 가져와 그리지 않는다.
- 감쌀 때는 값을 읽는 쪽을 안쪽에 둔다.
- `useContext` 는 자신보다 위에 있는 가장 가까운 provider 의 값을 읽는다.
- 화면이 안전 영역 값을 읽으므로 `SafeAreaProvider` 를 `NavigationContainer` 바깥에 둔다.

출처:

- [TanStack Query 시작하기][query]
- [react-native-safe-area-context `SafeAreaProvider`][safe-area-provider]
- [React Navigation `NavigationContainer`][nav-container]
- [React Navigation 로그인 흐름][nav-auth]
- [React `useContext`][use-context]

### provider 설정 파일

provider 에 넘기는 값을 모듈 최상위에서 한 번 만든다.

```ts
import { QueryClient } from "@tanstack/react-query";

export const queryClient: QueryClient = new QueryClient();
```

- 서버 캐시 client 와 내비게이션 테마를 여기에서 만들고, provider 묶음은 받아 쓰기만 한다.
- 서버 캐시 client 를 컴포넌트 안에서 만들지 않는다.
- 네트워크가 다시 연결됐을 때 다시 받아 오려면 `onlineManager` 를 문서의 모양대로 잇는다.
- 앱으로 돌아왔을 때 다시 받아 오려면 `AppState` 와 `focusManager` 를 문서의 모양대로 잇는다.
- 이 둘은 브라우저에서 쓰는 방식이 React Native 에 없어 따로 잇는 것이고, 필요할 때만 더한다.

출처:

- [TanStack Query 시작하기][query]
- [TanStack Query React Native][query-rn]

### 전역 스타일과 글꼴

- React Native 에는 모든 화면에 걸리는 전역 스타일 파일이 없다.
- 스타일은 `Text` 안의 `Text` 로만 이어지고, 앱 전체의 기본 글꼴은 정할 수 없다.
- 색, 글꼴 이름, 간격 값은 공용 토큰 모듈에 두고, 쓰는 컴포넌트의 스타일 파일이 가져온다.
- 글꼴 파일은 `expo-font` 의 config plugin 으로 앱 설정에 적어 빌드할 때 넣는다.
- 실행 중에 글꼴을 불러오면 다 불러올 때까지 스플래시를 띄워야 하므로, 그 일은 시작 흐름이 맡는다.

출처:

- [React Native `Text` 의 스타일 상속][rn-text-inherit]
- [Expo 글꼴][expo-fonts]

### 전역 Provider 를 만들 때 (Context)

전역 Provider 는 대개 React Context 로 만든다.  
Context 는 값을 아래로 넘기는 통로이고, 상태는 Provider 컴포넌트의 `useState` 가 갖는다.  
Context 와 Provider 컴포넌트는 공용 코드에 두고, provider 묶음이 가져와 감싼다.

- 서버 데이터는 Context 에 담지 않고 서버 캐시(`useQuery`)에서 읽는다.
- `value` 가 바뀌면 그 Context 를 읽는 컴포넌트가 모두 다시 렌더된다.
- 이전 값과 새 값은 `Object.is` 로 비교한다.
- 그래서 전역 Provider 에는 드물게 바뀌는 값(테마, 언어)만 두고, 자주 바뀌는 값은 그 값을 쓰는 화면 가까이에 둔다.
- Provider 는 화면을 `children` 으로 받는다.
- 감싸는 컴포넌트가 자기 상태를 바꿔도 `children` 은 다시 렌더할 필요가 없다는 것을 React 가 안다.
- `value` 에 렌더마다 새 객체를 넘기지 않고, 안의 값이 바뀔 때만 새 객체가 되게 `useMemo` 로 묶는다.
- 함께 바뀌지 않는 값은 Context 를 나눈다(예: 상태와, 바뀌지 않는 변경 함수).
- `createContext` 의 기본값은 위에 provider 가 하나도 없을 때만 쓰이고 바뀌지 않는다.
- 기본값에서 값을 바꾸는 함수는 오류를 내는 함수로 둔다.
- 기본값이 조용히 동작하면 Provider 를 빠뜨린 실수가 드러나지 않는다.

React 문서는 뜻 있는 기본값이 없으면 `null` 을 넣으라고 한다.  
이 스킬은 `null` 을 쓰지 않는 **code-conventions** 를 따라 기본값을 값과 같은 모양으로 둔다.

출처:

- [React `useContext`][use-context]
- [React `createContext`][create-context]
- [React 감싸는 컴포넌트와 `children`][children-wrap]
- [React reducer 와 context 로 넓히기][split-context]

```tsx
function failOutsideProvider(): never {
  throw new Error("ThemeProvider 안에서만 쓴다");
}

const DEFAULT_VALUE: ThemeValue = { theme: Theme.Dark, setTheme: failOutsideProvider };
const ThemeContext: Context<ThemeValue> = createContext<ThemeValue>(DEFAULT_VALUE);

export function ThemeProvider({ children }: { children: ReactNode }): ReactElement {
  const [theme, setTheme] = useState<Theme>(Theme.Dark);
  const value: ThemeValue = useMemo((): ThemeValue => ({ theme: theme, setTheme: setTheme }), [theme]);
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme(): ThemeValue {
  return useContext(ThemeContext);
}
```

### 기기에 남기는 앱 설정

테마, 글자 크기처럼 기기 저장소에 남기고 앱 전체가 읽는 설정을 만드는 모양이다.

- 기기 저장소(AsyncStorage)는 비동기라 렌더 중에 읽을 수 없다.
- 그래서 저장된 값을 `useState` 의 초기값 함수에서 읽지 못한다.
- 설정 하나의 저장 키, 기본값, 읽기, 저장은 기기 저장 파일 하나가 맡는다.
- Provider 의 상태는 기본값으로 시작하고, 저장된 값은 effect 가 읽어 상태에 넣는다.
- 이 effect 는 정리 함수에서 늦게 온 결과를 버리게 하고, 읽기만 하므로 두 번 돌아도 된다.
- 저장된 값을 읽기 전에 화면이 보이면 안 되는 설정은 읽기가 끝날 때까지 스플래시를 띄운다.
- 스플래시를 내리는 시점은 시작 흐름이 맡는다.
- 값을 바꾸는 함수가 상태를 바꿀 때 저장도 함께 한다.
- 읽은 값을 다시 저장하는 `useEffect` 를 두지 않는다.
- 이 상태는 Provider 한 곳만 갖고, 화면이 기기 저장소를 따로 읽어 두 번째 상태를 만들지 않는다.

출처:

- [Expo AsyncStorage][async-storage]
- [Expo `SplashScreen`][expo-splash]
- [React Effects][effects]

## 모르는 것

- 도메인의 업무 기능: 진입 파일은 도메인의 등록 함수만 알고, provider 묶음과 provider 설정 파일은 도메인을 모른다.
- 화면 목록, 화면 흐름, 로그인 확인: 화면 스택과 시작 흐름이 맡는다.
- 앱 이름, 아이콘, 스플래시 이미지, 글꼴 파일: 앱 설정(`app.json`)이 맡는다.

## 위아래와 잇는 자리

- 위: `package.json` 의 `main` 이 진입 파일을 가리킨다.
- 아래: 진입 파일이 `App` 을 등록하고, `App` 이 provider 묶음 안에 시작 흐름을 그린다.
- 옆: provider 묶음은 provider 설정 파일이 모듈 최상위에서 한 번 만든 값을 받아 쓴다.

## StrictMode

- `StrictMode` 를 쓸지는 저장소가 정하고, 켜거나 끄기 전에 사용자에게 묻는다.
- 쓰면 provider 묶음의 가장 바깥 한 곳에서 앱 전체를 감싼다.
- 화면이나 화면 스택마다 따로 감싸지 않는다.
- 앱의 일부만 감싸면 운영에서 일어날 수 있는 검사만 켜진다.
- 루트에서 켜지 않으면 처음 붙을 때 effect 를 한 번 더 돌리는 검사가 켜지지 않는다.
- React 문서는 루트를 대신 그려 주는 프레임워크라면 그 문서에서 켜는 방법을 확인하라고 한다.
- 켠 뒤에는 개발 빌드에서 effect 가 두 번 도는지 확인한다.

개발 모드에서만 아래를 한 번 더 하고, 운영 빌드에는 영향이 없다.

- 컴포넌트 함수, `useState`/`useMemo`/`useReducer` 에 넘긴 함수, 상태 갱신 함수를 두 번 부른다.
- 화면에 붙인 직후 effect 를 정리하고 다시 실행한다(붙이기 -> 떼기 -> 붙이기).
- ref 콜백을 정리하고 다시 부른다.
- 더는 쓰지 않는 API 를 쓰는지 검사한다.

두 번 돌아 결과가 달라지면 코드가 순수하지 않거나 정리 함수가 빠진 것이므로 원인을 고친다.

- 운영 빌드에서만 나는 문제와 import 방향은 `StrictMode` 가 잡지 않으므로 빌드와 lint 로 확인한다.
- 로그가 두 번 찍히거나 요청이 두 번 보여도 `StrictMode` 를 끄지 않는다.
- 두 번째 실행을 막는 표시(`useRef` 로 "이미 돌았다" 기록 등)를 두지 않는다.

출처:

- [React `StrictMode`][strict]
- [React Effects][effects]

## 라이브러리는 공식 문서 모양으로 쓴다

provider 와 전역 설정은 그 라이브러리 공식 문서의 예제 모양을 따른다.  
provider 를 한 번 더 감싸는 컴포넌트나 문서에 없는 옵션을 만들지 않는다.  
예시 코드가 따른 공식 문서는 그 코드나 규칙 가까이의 "출처" 목록에 있다.

- 문서에 없는 내부 속성, 비공개 함수를 읽거나 고치지 않는다.
- `node_modules` 의 소스를 고치거나 patch 하지 않는다.
- 라이브러리가 그린 뷰나 라이브러리가 정한 값을 밖에서 다시 바꾸지 않는다.

문서에 없는 동작은 라이브러리가 지켜 주지 않아, 버전이 바뀌면 경고 없이 깨진다.  
공식 문서에 있는 기능으로 안 되면 코드를 쓰기 전에 사용자에게 알린다.

## 판단 기준

서버 캐시 client 를 진입 파일이나 컴포넌트 안에서 새로 만들지 않는다.  
렌더 중에 만들면 렌더할 때마다 새로 생기고, `StrictMode` 에서는 두 번 생긴다.

```tsx
// 피할 형태 - 화면마다 캐시를 새로 만들어 같은 데이터를 화면마다 다시 받는다
export function ReportScreen(): ReactElement {
  const client: QueryClient = new QueryClient();
  return <QueryClientProvider client={client}>...</QueryClientProvider>;
}
```

앱을 켤 때 한 번만 돌아야 하는 초기화는 아래를 따른다.

- 컴포넌트의 `useEffect(..., [])` 에 두지 않는다.
- 컴포넌트는 다시 붙을 수 있고, `StrictMode` 에서는 effect 가 두 번 돈다.
- 그 초기화는 설정 모듈의 최상위에 두고, 진입 파일이나 `src/app` 의 파일이 그 모듈을 가져온다.
- 최상위 코드는 가져오는 순간 실행되므로, 아무 컴포넌트 파일의 최상위에나 두지 않는다.
- 진입 파일이 가져오는 모듈의 최상위 코드는 앱이 백그라운드에서 켜질 때도 실행된다.
- 화면이나 사용자의 답이 필요한 준비(권한 요청, 안내 창)는 최상위에 두지 않고 시작 흐름이 맡는다.
- effect 에 남기는 준비는 두 번 돌아도 결과가 같아야 한다.

출처:

- [React 앱 초기화하기][init-app]
- [Expo `TaskManager.defineTask`][expo-task-manager]

## 작업 순서

1. 아래 "끝내기 전 검사" 명령을 실행한다.
2. diff 를 아래 "적발 신호" 표와 한 줄씩 맞춰 본다.
3. 걸린 줄은 고치고, 남겨야 하면 사용자에게 알린다.
4. 저장소가 정한 타입 검사, lint, 테스트를 실행한다.

완료 기준: 검사 명령의 마지막 줄이 "통과"다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
# 적용한 저장소의 파일 이름으로 바꾼다
providers="src/app/Providers.tsx src/app/providerConfig.ts"
entry=$(ls index.ts index.tsx index.js 2>/dev/null | head -1)
[ -n "$entry" ] || { echo "실패: 진입 파일이 없어 검사하지 못했다"; exit 1; }
for file in $providers; do
  [ -f "$file" ] || { echo "실패: $file 이 없어 검사하지 못했다"; exit 1; }
done
failed=0
extra=$(grep -nvE '^(import .*;|[A-Za-z_.]+\(.*\);|[[:space:]]*)$' "$entry")
if [ -n "$extra" ]; then
  echo "들어 있다: $entry 에 import 와 전역 범위의 호출이 아닌 줄이 있다"
  echo "$extra"
  failed=1
fi
domain=$(grep -nE "^import .* from [\"']\.\./" $providers | grep -vE "from [\"']\.\./common/")
if [ -n "$domain" ]; then
  echo "들어 있다: provider 묶음이나 provider 설정 파일이 도메인을 import 한다"
  echo "$domain"
  failed=1
fi
count=$(grep -rn 'new QueryClient(' "$entry" App.tsx src --include='*.ts' --include='*.tsx' 2>/dev/null \
  | grep -vc '\.test\.')
if [ "$count" -ne 1 ]; then
  echo "어긋난다: 서버 캐시 client 를 만드는 곳이 ${count}곳이다(1곳이어야 한다)"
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

- 서버 캐시 라이브러리가 TanStack Query 가 아니면 `new QueryClient(` 를 그 라이브러리의 생성 함수로 바꾼다.
- 공용 코드의 폴더가 `src/common` 이 아니면 `\.\./common/` 을 그 폴더로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                        | 어긋나는 규칙                                   |
|-------------------------------------------------------------|-------------------------------------------------|
| 진입 파일에 컴포넌트, 훅, 태그, 조건문이 있다               | 진입 파일에는 import 와 전역 범위의 호출만 둔다 |
| 백그라운드 작업 정의를 컴포넌트나 훅 안에서 부른다          | 전역 범위의 등록은 진입 파일이 부른다           |
| provider 묶음이나 provider 설정 파일이 도메인을 import 한다 | provider 는 도메인을 모른다                     |
| `new QueryClient(` 가 테스트 밖에서 두 곳 이상 나온다       | 서버 캐시 client 는 하나다                      |
| 전역 Provider 의 `value` 에 렌더마다 새 객체를 넘긴다       | value 는 바뀔 때만 새로 만든다                  |
| 전역 Provider 가 서버 데이터를 Context 에 담는다            | 서버 데이터는 서버 캐시에 둔다                  |
| `useEffect(..., [])` 에서 한 번만 돌아야 하는 초기화를 한다 | 한 번만 도는 초기화는 모듈 최상위에 둔다        |
| 권한 요청이나 안내 창을 모듈 최상위에서 부른다              | 화면이 필요한 준비는 시작 흐름이 맡는다         |
| 기기 저장소를 `useState` 의 초기값 함수에서 읽으려 한다     | 기기 저장소는 비동기라 effect 가 읽는다         |
| 읽은 설정을 다시 저장하는 `useEffect` 가 있다               | 저장은 값을 바꾸는 함수 안에서 한다             |
| effect 가 두 번 도는 것을 `useRef` 표시로 막는다            | 원인을 고치고 표시로 막지 않는다                |
| `StrictMode` 를 묻지 않고 켜거나 껐다                       | 켜거나 끄기 전에 사용자에게 묻는다              |

[expo-register]: https://docs.expo.dev/versions/latest/sdk/expo/#registerrootcomponentcomponent
[expo-task-manager]: https://docs.expo.dev/versions/latest/sdk/task-manager/
[expo-splash]: https://docs.expo.dev/versions/latest/sdk/splash-screen/
[expo-fonts]: https://docs.expo.dev/develop/user-interface/fonts/
[async-storage]: https://docs.expo.dev/versions/latest/sdk/async-storage/
[rn-text-inherit]: https://reactnative.dev/docs/text#limited-style-inheritance
[strict]: https://react.dev/reference/react/StrictMode
[effects]: https://react.dev/learn/synchronizing-with-effects
[init-app]: https://react.dev/learn/you-might-not-need-an-effect#initializing-the-application
[use-context]: https://react.dev/reference/react/useContext
[create-context]: https://react.dev/reference/react/createContext
[children-wrap]: https://react.dev/reference/react/useMemo#should-you-add-usememo-everywhere
[split-context]: https://react.dev/learn/scaling-up-with-reducer-and-context
[query]: https://tanstack.com/query/latest/docs/framework/react/quick-start
[query-rn]: https://tanstack.com/query/latest/docs/framework/react/react-native
[nav-container]: https://reactnavigation.org/docs/7.x/hello-react-navigation
[nav-auth]: https://reactnavigation.org/docs/7.x/auth-flow
[safe-area-provider]: https://github.com/AppAndFlow/react-native-safe-area-context/blob/main/docs/docs/api/safe-area-provider.mdx
