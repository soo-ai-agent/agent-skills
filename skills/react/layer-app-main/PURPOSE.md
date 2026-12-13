# layer-app-main 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 진입 규칙 스킬(`layer-app-main`)의 구성을 React Native(Expo)에 맞게 옮겼습니다.
- 맡는 일: 진입 파일, `src/app` 의 provider 묶음, provider 설정 파일에 둘 것과 두지 않을 것을 정합니다.
- 맡지 않는 일: 루트 컴포넌트 파일 `App.tsx` 는 `layer-app-root` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                                     | 이 스킬                                                       |
|----------------------------------------------------|---------------------------------------------------------------|
| `src/main.tsx` 가 `#root` 에 `createRoot`          | 진입 파일이 `registerRootComponent` 로 등록                   |
| `src/app/app.tsx` 와 `RouterProvider`              | `layer-app-root` 가 맡고, 내비게이션은 provider 묶음에 둠     |
| 진입은 `@/features/` 를 import 하지 않음           | 진입 파일은 도메인의 전역 등록 함수만 가져옴                  |
| 전역 스타일 파일과 글꼴 등록                       | 전역 스타일 파일이 없어 토큰 모듈과 `expo-font` config plugin |
| 로그인 확인과 오류 경계는 라우터                   | 로그인 확인은 화면 스택, 오류 경계는 뺌                       |
| 한 기능의 Provider 를 두면 모든 화면이 다시 그려짐 | 뺌                                                            |
| `createContext` 의 기본값은 `null`                 | 값과 같은 모양의 기본값, 변경 함수는 오류를 냄                |
| 브라우저 저장소를 `useState` 초기값 함수에서 읽음  | 기기 저장소는 비동기라 effect 가 읽음                         |
| `StrictMode` 는 `src/main.tsx` 에서 감쌈           | 쓸지는 저장소가 정하고, 쓰면 provider 묶음의 가장 바깥        |
| 문서에 없는 래퍼, 상수, 요청 함수 층 금지          | provider 를 한 번 더 감싸는 컴포넌트와 문서에 없는 옵션 금지  |
| 걸린 줄에 남기는 이유를 주석으로 닮                | 사용자에게 알림                                               |
| Context 주의글(개인 블로그) 링크                   | 뺌. React 문서의 해당 부분으로 바꿈                           |

- 오류 경계는 React Navigation 7 문서에서 화면마다 정하는 방법을 찾지 못해 뺐습니다.
- "모든 화면이 다시 그려진다"는 화면을 `children` 으로 받으면 맞지 않아 뺐습니다.
- 래퍼 금지를 좁힌 이유는 **code-conventions** 가 공용 HTTP 모듈과 공용 기기 저장 모듈을 쓰게 하기 때문입니다.
- 주석을 뺀 이유는 **code-conventions** 가 주석을 `TODO` 와 공식 문서 링크에만 쓰게 하기 때문입니다.

## 공식 문서 확인

2026-12-13 에 Expo SDK 54, React Native 0.81, React 19, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                               | 확인한 원본                                                                 |
|-----------------------------------------------------------|-----------------------------------------------------------------------------|
| `registerRootComponent` 가 하는 일                        | `expo/expo` `sdk-54` 의 `docs/public/static/data/v54.0.0/expo.json`         |
| `defineTask` 는 전역 범위, 백그라운드에서는 화면이 없음   | `expo/expo` `sdk-54` 의 `expo-task-manager.json`                            |
| 스플래시를 띄운 채 준비하기                               | `expo/expo` `sdk-54` 의 `docs/pages/versions/v54.0.0/sdk/splash-screen.mdx` |
| 글꼴은 config plugin 권장, 실행 중 로딩은 스플래시와 함께 | `expo/expo` `sdk-54` 의 `docs/pages/develop/user-interface/fonts.mdx`       |
| AsyncStorage 는 비동기                                    | `expo/expo` `sdk-54` 의 `docs/pages/versions/v54.0.0/sdk/async-storage.mdx` |
| 스타일 상속은 `Text` 안에서만, 기본 글꼴 없음             | `facebook/react-native-website` 의 `docs/text.md`                           |
| `StrictMode` 의 검사와 일부만 감쌀 때                     | `reactjs/react.dev` 의 `reference/react/StrictMode.md`                      |
| effect 를 ref 로 막지 않기, 늦게 온 결과 버리기           | `reactjs/react.dev` 의 `learn/synchronizing-with-effects.md`                |
| 한 번만 도는 초기화와 최상위 코드의 주의                  | `reactjs/react.dev` 의 `learn/you-might-not-need-an-effect.md`              |
| 가장 가까운 provider, `Object.is`, `useMemo`              | `reactjs/react.dev` 의 `reference/react/useContext.md`                      |
| 기본값은 provider 가 없을 때만, `null` 권고               | `reactjs/react.dev` 의 `reference/react/createContext.md`                   |
| 감싸는 컴포넌트는 `children` 으로 받기                    | `reactjs/react.dev` 의 `reference/react/useMemo.md`                         |
| 상태와 변경 함수의 Context 나누기                         | `reactjs/react.dev` 의 `learn/scaling-up-with-reducer-and-context.md`       |
| client 는 컴포넌트 밖에서 한 번                           | `TanStack/query` 의 `docs/framework/react/quick-start.md`                   |
| `onlineManager`, `focusManager`                           | `TanStack/query` 의 `docs/framework/react/react-native.md`                  |
| 로그인 상태에 따라 화면을 다르게 정의                     | `react-navigation.github.io` 의 `version-7.x/auth-flow.md`                  |
| `NavigationContainer` 는 루트에서 한 번                   | `react-navigation.github.io` 의 `version-7.x/hello-react-navigation.md`     |
| `SafeAreaProvider` 는 루트 컴포넌트에                     | `react-native-safe-area-context` 의 `docs/docs/api/safe-area-provider.mdx`  |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- React Native 와 Expo 문서에서 `StrictMode` 를 켜는 방법은 찾지 못했습니다.
- 그래서 provider 묶음의 가장 바깥에서 감쌌을 때 모든 검사가 켜지는지는 확인하지 못했습니다.
- `SafeAreaProvider` 를 `NavigationContainer` 바깥에 두는 순서는 문서의 문장이 아니라 `useContext` 규칙에서 끌어낸 것입니다.
- 진입 파일의 세 단계 순서와 "도메인의 등록 함수만 가져온다"는 문서가 아니라 이 스킬이 정한 관례입니다.
