# layer-domain-components-button 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 버튼 규칙 스킬(`layer-features-components-button`)을 React Native 앱의 버튼에 맞게 다시 썼습니다.
- 맡는 일: 공용 버튼을 쓰는 법, 직접 그리는 누르는 것의 역할과 이름, `onPress` 에 넘길 것, 누를 수 없게 막는 법을 정합니다.
- 맡지 않는 일: 컴포넌트와 스타일 파일의 일반 규칙은 `layer-domain-components` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                              | 이 스킬                                                        |
|---------------------------------------------|----------------------------------------------------------------|
| `onClick`                                   | `onPress`                                                      |
| 자기 상태면 `useState` 의 setter 를 바로 씀 | 상태는 훅이 갖고, 누르는 쪽은 받은 함수를 넘김                 |
| 서버 데이터를 바꾸는 버튼은 `useMutation`   | 훅이 준 함수를 넘기고, 훅이 `services` 를 부름                 |
| 요청 본문은 `utils/` 가 만듦                | 요청 본문은 `services` 가 만듦                                 |
| 공용 `Button`(`@/components/ui/button`)     | 공용 `Button` 에 기본 모양을 펼치고 종류를 enum 으로 고름      |
| 클릭하는 `<div>` 를 두지 않음               | `View` 에 터치 이벤트를 달지 않음                              |
| 아이콘 버튼은 `aria-label`                  | 글자가 없으면 `accessibilityLabel`, 역할은 `accessibilityRole` |
| 요청 중에는 `disabled`                      | 훅이 진행 중에 다시 누른 것을 버리고, 보여야 하면 `disabled`   |
| 창을 여는 버튼은 창 스킬                    | 뺌                                                             |
| CSS 모듈                                    | `.styles.ts` 의 스타일 표                                      |

- 옮겨 온 프로젝트는 `useMutation` 을 쓰지 않아 그 규칙을 훅과 `services` 로 바꿨습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-components-button` 입니다.

## 공식 문서 확인

2026-12-16 에 React Native 0.81 기준으로 확인했습니다.  
문서 사이트 대신 `facebook/react-native-website` 저장소의 파일을 읽었습니다.

| 스킬의 내용                                               | 확인한 원본                                       |
|-----------------------------------------------------------|---------------------------------------------------|
| `Button` 은 모양을 거의 바꿀 수 없음                      | `docs/button.md`                                  |
| `Pressable` 의 `disabled`, `hitSlop`                      | `docs/pressable.md`                               |
| `TouchableOpacity` 의 `activeOpacity`                     | `versioned_docs/version-0.81/touchableopacity.md` |
| `accessibilityRole` 의 `button`, `checkbox`, `radio`      | `docs/accessibility.md`                           |
| `accessibilityState` 의 `disabled`, `checked`, `selected` | `docs/accessibility.md`                           |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- React Native 0.81 부터 0.84 까지의 문서는 `TouchableOpacity` 대신 `Pressable` 이 더 오래 쓸 수 있는 방법이라고 안내합니다.
- 아직 나오지 않은 다음 버전의 문서는 `TouchableOpacity` 를 deprecated 로 적고 `Pressable` 을 쓰라고 합니다.
- 옮겨 온 프로젝트는 React Native 0.81 에서 `TouchableOpacity` 의 `activeOpacity` 를 규칙으로 쓰고 있어 그대로 적었습니다.
- React Native 를 올릴 때는 이 규칙을 `Pressable` 로 바꿀지 다시 정해야 합니다.
- 누르는 영역의 최소 크기는 문서가 아니라 옮겨 온 프로젝트의 공용 토큰(44)입니다.
- "기본 모양을 펼친다", "`onPress` 에 이름 있는 함수를 넘긴다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
