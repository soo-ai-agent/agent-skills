# layer-app-root 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 `index.html` 규칙 스킬(`layer-app-html`)의 구성을 React Native(Expo)의 `App.tsx` 에 맞게 옮겼습니다.
- 맡는 일: 루트 컴포넌트 파일 `App.tsx` 에 둘 것과 `src/app`, 진입 파일, 앱 설정으로 보낼 것을 정합니다.
- 맡지 않는 일: `src/app` 의 파일과 진입 파일 안쪽의 규칙은 맡지 않습니다.
- 모델 한정 주의: 없음

## 공식 문서 확인

2026-12-13 에 Expo SDK 54, React Native 0.81, React Navigation 7 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                               | 확인한 원본                                                                 |
|-----------------------------------------------------------|-----------------------------------------------------------------------------|
| `AppRegistry` 는 JS 진입점이고 Expo 에서는 직접 쓰지 않음 | `facebook/react-native-website` 의 `docs/appregistry.md`                    |
| `registerRootComponent` 가 하는 일                        | `expo/expo` `sdk-54` 의 `docs/public/static/data/v54.0.0/expo.json`         |
| `main` 을 직접 정하면 `registerRootComponent` 가 필요     | `expo/expo` `sdk-54` 의 `docs/pages/versions/v54.0.0/sdk/expo.mdx`          |
| `defineTask` 는 전역 범위에서 부름                        | `expo/expo` `sdk-54` 의 `expo-task-manager.json`                            |
| `preventAutoHideAsync` 는 전역 범위 권장                  | `expo/expo` `sdk-54` 의 `expo-splash-screen.json`                           |
| 스플래시는 config plugin 권장                             | `expo/expo` `sdk-54` 의 `docs/pages/versions/v54.0.0/sdk/splash-screen.mdx` |
| 앱 이름, 아이콘, 방향, 밝은/어두운 모드                   | `expo/expo` `sdk-54` 의 `app-config-schema.json`                            |
| `StatusBar` 여러 개와 props 합치기                        | `facebook/react-native-website` 의 `docs/statusbar.md`                      |
| `NavigationContainer` 는 루트에서 한 번                   | `react-navigation.github.io` 의 `version-7.x/hello-react-navigation.md`     |
| `SafeAreaProvider` 는 루트 컴포넌트에                     | `react-native-safe-area-context` 의 `docs/docs/api/safe-area-provider.mdx`  |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- Expo 문서 링크의 `#registerrootcomponentcomponent` 는 React Native 문서가 쓰는 주소를 그대로 썼습니다.
- Expo 문서 링크의 `#common-questions` 는 원본의 제목에서 추정한 주소입니다.
