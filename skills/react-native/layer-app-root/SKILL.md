---
name: layer-app-root
description: >-
  React Native(Expo) 앱의 루트 컴포넌트 파일 `App.tsx` 의 작성 규칙.
  `App.tsx` 를 쓰거나 고치거나 리뷰할 때 사용한다.
  앱에서 가장 바깥에 그려지는 이 파일에 무엇을 두고, 무엇을 `src/app`, 진입 파일, 앱 설정으로 보내는지 정한다.
  "App.tsx 고쳐도 되나", "provider 추가", "NavigationContainer 어디에", "SafeAreaProvider", "StatusBar",
  "전역 상태", "앱 시작할 때 실행", "스플래시", "앱 이름", "아이콘", "registerRootComponent" 요청에도 사용한다.
applies-to: [react-native]
---

# 앱 루트 컴포넌트

`App.tsx` 는 앱에서 가장 바깥에 그려지는 컴포넌트를 내보내는 파일이다.  
진입 파일(`index.ts`)이 이 컴포넌트를 등록하면 네이티브가 루트 뷰에 그린다.  
`App.tsx` 는 provider 묶음 안에 시작 흐름을 넣어 그리는 일만 한다.

**`App.tsx` 는 최대한 고치지 않는다.**  
이 파일은 어떤 도메인에도 속하지 않고 모든 화면의 바깥에 있다.  
여기에 둔 상태와 효과는 모든 화면에 걸리므로, 앱을 조립하는 코드는 `src/app` 의 파일이 나눠 맡는다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **code-conventions** - `src/app` 과 도메인 폴더, **ts-react** - 컴포넌트의 타입

## 용어

| 낱말                    | 뜻                                                                       |
|-------------------------|--------------------------------------------------------------------------|
| 루트 컴포넌트           | 앱에서 가장 바깥에 그려지는 컴포넌트                                     |
| 진입 파일               | `package.json` 의 `main` 이 가리키는 파일(`index.ts`)                    |
| `registerRootComponent` | 넘겨받은 컴포넌트를 앱의 루트 뷰에 처음 그릴 컴포넌트로 정하는 Expo 함수 |
| `AppRegistry`           | React Native 앱을 실행하는 JS 진입점                                     |
| provider                | 아래에 있는 모든 컴포넌트에 값을 내려 주는 컴포넌트                      |
| 전역 범위               | 함수나 컴포넌트 안이 아닌 파일의 맨 바깥                                 |
| 앱 설정                 | 앱 이름, 아이콘, 스플래시 설정을 적는 `app.json`                         |

- `registerRootComponent` 는 안에서 React Native 의 `AppRegistry.registerComponent` 를 부른다.
- Expo 프로젝트에서는 `AppRegistry` 를 직접 부르지 않고 `registerRootComponent` 를 쓴다.
- `main` 을 직접 정한 프로젝트에서는 `export default` 만으로 루트가 되지 않고 `registerRootComponent` 를 불러야 한다.

출처:

- [React Native `AppRegistry`][rn-appregistry]
- [Expo `registerRootComponent`][expo-register]
- [Expo 진입 파일을 직접 정할 때][expo-main-file]

## 한눈에

- 맡는 파일: `App.tsx` 하나.
- 하는 일: `src/app` 의 provider 묶음 안에 시작 흐름 컴포넌트를 넣어 그린다.
- 꼭 지킬 것:
  - `App.tsx` 는 최대한 고치지 않는다.
  - 아래 "꼭 있는 항목"만 둔다.
  - "다른 곳으로 보내는 것"은 이 파일에 두지 않는다.

## 맡는 파일

### 꼭 있는 항목

`App.tsx` 에는 아래 항목만 둔다.

| 항목                                          | 하는 일                            | 왜 여기에 두는가                          |
|-----------------------------------------------|------------------------------------|-------------------------------------------|
| `import type { ReactElement } from "react"`   | 반환 타입을 가져온다               | 함수의 반환 타입을 반드시 적는다          |
| `src/app` 의 provider 묶음 import             | 앱 전체를 감쌀 컴포넌트를 가져온다 | 루트 컴포넌트가 가장 바깥에 그린다        |
| `src/app` 의 시작 흐름 import                 | 처음 보일 흐름을 가져온다          | provider 안에서 가장 먼저 그려진다        |
| `export default function App(): ReactElement` | 루트 컴포넌트를 내보낸다           | 진입 파일이 이 컴포넌트를 가져와 등록한다 |
| provider 묶음 안에 시작 흐름을 넣은 태그      | 화면 전체를 그린다                 | 이 파일이 맡은 유일한 일이다              |

```tsx
import type { ReactElement } from "react";
import { Providers } from "./src/app/Providers";
import { StartupFlow } from "./src/app/StartupFlow";

export default function App(): ReactElement {
  return (
    <Providers>
      <StartupFlow />
    </Providers>
  );
}
```

- `Providers` 와 `StartupFlow` 는 예시 이름이고, 적용한 저장소의 `src/app` 에 있는 이름을 쓴다.
- `App` 은 props 를 받지 않는다.
- `App` 은 훅을 부르지 않고 상태를 갖지 않는다.
- `App` 은 조건에 따라 다른 것을 그리지 않는다.
- import 는 `react` 의 타입과 `./src/app` 의 컴포넌트뿐이다.

### 다른 곳으로 보내는 것

아래는 `App.tsx` 에 두지 않는다.

| 넣고 싶은 것                                                               | 둘 곳                                               |
|----------------------------------------------------------------------------|-----------------------------------------------------|
| provider(`SafeAreaProvider`, `NavigationContainer`, `QueryClientProvider`) | `src/app` 의 provider 묶음                          |
| provider 에 넘기는 값(query client, 내비게이션 테마)                       | `src/app` 의 provider 설정 파일                     |
| 상태 표시줄(`StatusBar`)                                                   | `src/app` 의 provider 묶음, 화면마다 다르면 그 화면 |
| 화면 스택과 화면 등록(`Stack.Screen`)                                      | `src/app` 의 화면 스택 파일                         |
| 시작 준비 상태, 스플래시를 숨기는 시점                                     | `src/app` 의 시작 흐름과 그 도메인의 훅             |
| 백그라운드 작업 정의(`TaskManager.defineTask`)                             | 진입 파일(`index.ts`)이 전역 범위에서 부른다        |
| 앱 이름, 아이콘, 스플래시 이미지, 화면 방향, 밝은/어두운 모드 고정         | 앱 설정(`app.json`)                                 |
| 스타일(`StyleSheet`), 화면에 보이는 태그(`View`, `Text`)                   | 그 화면이나 컴포넌트의 `.tsx` 와 `.styles.ts`       |

- `NavigationContainer` 는 모든 내비게이터를 감싸야 하고 앱의 루트에서 한 번만 그린다.
- `SafeAreaProvider` 는 앱의 루트 컴포넌트에 더해야 한다.
- 두 문서의 예시는 이 둘을 `App.tsx` 에 직접 적지만, 조건은 루트에서 그리는 것이지 파일 이름이 아니다.
- provider 묶음을 `App` 이 가장 바깥에 그리면 두 조건이 그대로 지켜진다.
- `StatusBar` 는 여러 개를 함께 그릴 수 있고, props 는 그려진 순서대로 합쳐진다.
- `TaskManager.defineTask` 는 전역 범위에서 불러야 하고 컴포넌트 안에서는 부를 수 없다.
- 앱이 백그라운드에서 켜질 때는 화면을 그리지 않으므로, `App` 안에 적은 코드는 그때 실행되지 않는다.
- `SplashScreen.preventAutoHideAsync()` 도 컴포넌트나 훅 안이 아니라 전역 범위에서 부르도록 권장된다.
- 스플래시 설정은 실행 중에 정할 수 없는 값이라 `expo-splash-screen` 의 config plugin 으로 앱 설정에 적는다.
- 앱 이름과 아이콘은 홈 화면에 보이는 값이라 `App.tsx` 의 코드가 아니라 앱 설정에 적는다.

출처:

- [React Navigation `NavigationContainer`][nav-container]
- [react-native-safe-area-context `SafeAreaProvider`][safe-area-provider]
- [React Native `StatusBar`][rn-statusbar]
- [Expo `TaskManager.defineTask`][expo-task-manager]
- [Expo `SplashScreen`][expo-splash]
- [Expo 앱 설정][expo-app-config]

```tsx
// 피할 형태 - provider, 상태, 효과를 App.tsx 에 직접 적었다
export default function App(): ReactElement {
  const [isReady, setIsReady] = useState<boolean>(false);

  useEffect((): void => {
    prepare().then((): void => setIsReady(true));
  }, []);

  return (
    <SafeAreaProvider>
      <NavigationContainer>{isReady ? <Router /> : <Splash />}</NavigationContainer>
    </SafeAreaProvider>
  );
}
```

## 모르는 것

- 어떤 provider 가 있는지와 그 순서.
- 화면 목록, 화면 흐름, 시작 준비가 끝났는지.
- 앱 이름, 아이콘, 스플래시.
- 자신이 어떻게 등록되는지.

## 위아래와 잇는 자리

- 위: 진입 파일이 `import App from "./App"` 으로 가져와 `registerRootComponent(App)` 으로 등록한다.
- 아래: `src/app` 의 provider 묶음과 시작 흐름을 가져와 그린다.
- `App` 을 내보내는 방식이나 파일 위치를 바꾸면 진입 파일과 테스트의 import 도 같은 변경에서 고친다.
- 전역 범위에서 해야 하는 등록은 `App.tsx` 가 아니라 진입 파일이 `registerRootComponent` 보다 먼저 부른다.

## 판단 기준

무언가를 `App.tsx` 에 더하고 싶으면 아래 순서로 본다.

1. "다른 곳으로 보내는 것" 표에 있으면 `App.tsx` 에 두지 않고 그 자리로 보낸다.
2. 표에 없으면 `App.tsx` 에 두지 않고 사용자에게 알린다.

가져오는 컴포넌트의 이름이나 경로가 바뀌어 import 를 고치는 것은 더하는 것이 아니다.

## 작업 순서

1. `App.tsx` 에서 바뀐 줄을 "꼭 있는 항목" 표와 한 줄씩 맞춰 본다.
2. 표에 없는 줄은 "다른 곳으로 보내는 것" 표의 자리로 옮긴다.
3. 아래 "끝내기 전 검사" 명령을 실행한다.
4. 저장소가 정한 타입 검사, lint, 테스트를 실행한다.

완료 기준: 검사 명령의 마지막 줄이 "통과"다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
[ -f App.tsx ] || { echo "실패: App.tsx 가 없어 검사하지 못했다"; exit 1; }
failed=0
for pattern in 'import type { ReactElement } from "react";' 'export default function App(): ReactElement {'; do
  if grep -qF "$pattern" App.tsx; then
    echo "있음: $pattern"
  else
    echo "없음: $pattern - 꼭 있는 항목이 빠졌다"
    failed=1
  fi
done
outside=$(grep -nE '^import ' App.tsx | grep -vE 'from "react";$|from "\./src/app/[A-Za-z]+";$')
if [ -n "$outside" ]; then
  echo "들어 있다: react 와 ./src/app 밖에서 가져온 것이 있다"
  echo "$outside"
  failed=1
fi
forbidden=$(grep -nE '(^|[^A-Za-z_.])use[A-Z][A-Za-z]*\(|StyleSheet|(^|[[:space:]])(const|let|if)[[:space:]]' App.tsx)
if [ -n "$forbidden" ]; then
  echo "들어 있다: 훅, 상태, 조건, 스타일이 App.tsx 에 있다"
  echo "$forbidden"
  failed=1
fi
entry=$(ls index.ts index.tsx index.js 2>/dev/null | head -1)
if [ -n "$entry" ] && grep -qF 'registerRootComponent(App)' "$entry"; then
  echo "있음: $entry 가 App 을 registerRootComponent 로 등록한다"
else
  echo "없음: 진입 파일이 registerRootComponent(App) 을 부르지 않는다"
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

| 신호                                                 | 어긋나는 규칙                                 |
|------------------------------------------------------|-----------------------------------------------|
| 꼭 필요하지 않은 변경이 `App.tsx` 에 있다            | `App.tsx` 는 최대한 고치지 않는다             |
| `App` 안에 `useState`, `useEffect` 같은 훅이 있다    | 훅을 부르지 않고 상태를 갖지 않는다           |
| `App` 이 조건에 따라 다른 화면을 그린다              | 시작 준비 상태는 시작 흐름이 맡는다           |
| provider 나 `StatusBar` 를 `App.tsx` 에 직접 적었다  | provider 는 `src/app` 의 provider 묶음에 둔다 |
| `react` 와 `./src/app` 밖에서 가져온 import 가 있다  | 꼭 있는 항목만 둔다                           |
| 백그라운드 작업 정의나 전역 등록이 `App.tsx` 에 있다 | 전역 범위의 등록은 진입 파일이 맡는다         |
| 앱 이름, 아이콘, 스플래시를 코드로 정하려 한다       | 앱 설정(`app.json`)에 적는다                  |

[rn-appregistry]: https://reactnative.dev/docs/appregistry
[rn-statusbar]: https://reactnative.dev/docs/statusbar
[expo-register]: https://docs.expo.dev/versions/latest/sdk/expo/#registerrootcomponentcomponent
[expo-main-file]: https://docs.expo.dev/versions/latest/sdk/expo/#common-questions
[expo-task-manager]: https://docs.expo.dev/versions/latest/sdk/task-manager/
[expo-splash]: https://docs.expo.dev/versions/latest/sdk/splash-screen/
[expo-app-config]: https://docs.expo.dev/versions/latest/config/app/
[nav-container]: https://reactnavigation.org/docs/7.x/hello-react-navigation
[safe-area-provider]: https://github.com/AppAndFlow/react-native-safe-area-context/blob/main/docs/docs/api/safe-area-provider.mdx
