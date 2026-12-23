# layer-domain-components-dialog 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 창 규칙 스킬(`layer-features-components-dialog`)을 React Native 앱의 창에 맞게 다시 썼습니다.
- 맡는 일: 확인 창과 시트를 `Modal` 로 그리는 법, 열림 상태의 자리, 닫는 길, 알림 도구로 띄우는 안내를 정합니다.
- 맡지 않는 일: 버튼은 `layer-domain-components-button` 이, 컴포넌트의 일반 규칙은 `layer-domain-components` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                              | 이 스킬                                                 |
|---------------------------------------------|---------------------------------------------------------|
| 창을 여는 버튼, 창, 창 안 내용 세 파일      | 창 컴포넌트 하나와 열림 상태 훅                         |
| Radix 의 `Dialog.Root`, `Dialog.Trigger`    | React Native 의 `Modal` 과 `visible`                    |
| 창이 열림 상태를 `useState` 로 가짐         | 훅이 열림 상태를 갖고 화면이 창에 넘김                  |
| 열렸을 때만 창 안 내용을 그려 입력값을 버림 | 늘 그려 두고 `visible` 로 여닫음                        |
| 입력값은 창 안 내용의 hook 이 가짐          | 입력값은 화면이 부르는 훅이 갖고, 닫는 함수가 되돌림    |
| 저장은 `useMutation`, 성공하면 창을 닫음    | 화면이 닫고 그 일을 하는 함수를 넘김                    |
| 삭제 확인은 요청이 끝날 때까지 창을 남김    | 확인을 누르면 닫고, 실패는 알림 도구로 알림             |
| 없음                                        | 공용 확인 창, 알림 도구(`Alert`, `ToastAndroid`)를 더함 |
| 없음                                        | `onRequestClose` 와 `accessibilityViewIsModal` 을 더함  |

- 세 파일로 나누는 규칙은 `Modal` 에 Trigger 가 없어 뺐습니다.
- 옮겨 온 프로젝트에는 입력값이 있는 `Modal` 창이 없습니다.
- 그래서 "입력값이 있는 창" 절은 그 프로젝트의 구조(상태는 훅)와 React 문서로 적은 것이고, 실제 코드로 확인한 것이 아닙니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-components-dialog` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                          | 확인한 원본                                                    |
|------------------------------------------------------|----------------------------------------------------------------|
| `Modal` 의 `visible`, `transparent`, `animationType` | `facebook/react-native-website` 의 `docs/modal.md`             |
| `onRequestClose` 는 Android 의 뒤로 가기에서 불림    | `facebook/react-native-website` 의 `docs/modal.md`             |
| `accessibilityViewIsModal`                           | `facebook/react-native-website` 의 `docs/accessibility.md`     |
| `Alert` 의 `cancelable`, `onDismiss`, 버튼 스타일    | `facebook/react-native-website` 의 `docs/alert.md`             |
| `ToastAndroid` 는 Android 의 기능                    | `facebook/react-native-website` 의 `docs/toastandroid.md`      |
| effect 로 상태를 되돌리지 않고 이벤트에서 처리       | `reactjs/react.dev` 의 `learn/you-might-not-need-an-effect.md` |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- `Alert` 의 `cancelable` 과 `onDismiss` 는 Android 에만 있는 옵션입니다.
- `accessibilityViewIsModal` 은 iOS 에만 있는 속성입니다.
- "공용 확인 창을 쓴다", "알림 도구는 훅과 서비스가 부른다", "창은 화면의 맨 아래에 모아 그린다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
