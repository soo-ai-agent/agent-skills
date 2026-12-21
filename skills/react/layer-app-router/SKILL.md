---
name: layer-app-router
description: >-
  React Native(React Navigation) 앱의 화면 스택 파일(`src/app/Router.tsx`)과 param list 타입의 작성 규칙.
  본 화면을 네이티브 스택에 등록하고, 화면 이름과 화면이 받는 params 를 타입 한 곳에 적는 일을 쓰거나 고치거나 리뷰할 때 사용한다.
  "화면 추가", "화면 등록", "Stack.Screen", "params 넘기기", "화면 이동", "뒤로 가기", "처음 화면" 요청에도 사용한다.
applies-to: [react-native]
---

# 화면 스택

화면 스택 파일은 본 화면을 네이티브 스택 하나에 등록한다.  
웹의 주소(path) 자리에는 화면 이름이 있고, 화면 이름과 화면이 받는 params 는 param list 타입 한 곳에 적는다.  
`src/app` 은 도메인의 화면과 공용 코드를 import 하고, 도메인과 공용 코드는 `src/app` 을 import 하지 않는다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-app-main** - provider 묶음과 라이브러리를 쓰는 모양, **layer-app-root** - `App.tsx`

## 한눈에

- 맡는 파일: 화면 스택 파일(`src/app/Router.tsx`), param list 타입 파일(`src/common/types/navigationTypes.ts`).
- 하는 일: 본 화면을 스택 하나에 등록하고, 화면 이름과 params 를 타입 한 곳에 적는다.
- 꼭 지킬 것:
  - 화면 스택 컴포넌트는 훅도 props 도 상태도 갖지 않는다.
  - 화면은 `component` 로 걸고 props 를 넘기지 않는다.
  - 화면 이름과 params 는 param list 타입 한 곳에만 적는다.
  - 본 화면은 스택 하나에 나란히 등록하고, 스택 안에 스택을 넣지 않는다.
  - 본 화면에 들어가기 전 조건(온보딩, 권한, 동의)은 화면 스택이 확인하지 않는다.
  - 헤더와 전환 효과는 `Stack.Navigator` 의 `screenOptions` 한 곳에서 정한다.

파일 이름과 화면 이름은 예시이고, 적용한 저장소의 이름을 쓴다.

## 맡는 파일

### 화면 스택 파일

`Stack.Navigator` 안에 `Stack.Screen` 을 화면마다 한 줄씩 둔다.

```tsx
import type { ReactElement } from "react";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { HomeScreen } from "../home/screens/HomeScreen";
import { PlaceSearchScreen } from "../place/screens/PlaceSearchScreen";
import { RouteCompareScreen } from "../route/screens/RouteCompareScreen";
import type { RootStackParamList } from "../common/types/navigationTypes";

// https://reactnavigation.org/docs/native-stack-navigator/
const Stack: ReturnType<typeof createNativeStackNavigator<RootStackParamList>> =
  createNativeStackNavigator<RootStackParamList>();

export function Router(): ReactElement {
  return (
    <Stack.Navigator screenOptions={{ headerShown: false, animation: "none" }}>
      <Stack.Screen name="Home" component={HomeScreen} />
      <Stack.Screen name="PlaceSearch" component={PlaceSearchScreen} />
      <Stack.Screen name="RouteCompare" component={RouteCompareScreen} />
    </Stack.Navigator>
  );
}
```

- `Stack` 은 모듈 최상위에서 한 번 만들고, 컴포넌트 안에서 만들지 않는다.
- `createNativeStackNavigator` 에 param list 를 넘기면 화면 이름과 params 를 타입으로 검사한다.
- 맨 위에 등록한 화면이 처음 보이는 화면이다.
- `component` 에는 컴포넌트를 그대로 넘기고, inline 함수를 넘기지 않는다.
- inline 함수를 넘기면 부모가 다시 렌더될 때 화면이 떼어졌다 붙어 상태를 잃는다.
- render callback 으로 화면에 props 를 넘기지 않는다.
- render callback 을 쓰면 React Navigation 이 화면에 거는 다시 렌더 최적화가 빠진다.
- 헤더는 스택이 그리지 않고(`headerShown: false`), 뒤로 가기 버튼은 화면이 그린다.
- 모든 화면에 같은 옵션은 `screenOptions` 한 곳에 적는다.
- 화면 코드를 늦게 불러오는 `getComponent` 와 `React.lazy` 는 실제로 느려진 것을 확인한 뒤에만 쓴다.
- 코드를 정리하려고 내비게이터를 겹치지 않는다.
- import 는 도메인의 `screens` 와 공용 코드, 라이브러리뿐이다.

출처:

- [React Navigation Native Stack Navigator][nav-native-stack]
- [React Navigation 첫 화면과 `component`][nav-hello]
- [React Navigation `Screen`][nav-screen]
- [React Navigation 로그인 흐름][nav-auth]
- [React Navigation 내비게이터를 겹칠 때][nav-nesting]

```tsx
// 피할 형태 - 스택이 조건을 확인하고, inline 함수로 화면에 props 를 넘긴다
export function Router(): ReactElement {
  const isAgreed: boolean = useConsent();

  if (!isAgreed) {
    return <ConsentScreen />;
  }

  return (
    <Stack.Navigator>
      <Stack.Screen name="Home" component={() => <HomeScreen isAgreed={isAgreed} />} />
    </Stack.Navigator>
  );
}
```

### param list 타입 파일

화면 이름과 그 화면이 받는 params 를 한 타입에 적는다.

```ts
export type RootStackParamList = {
  Home: undefined;
  PlaceSearch: PlaceSearchParams;
  RouteCompare: RouteCompareParams;
};
```

- param list 는 `type` 으로 선언하고, `interface` 로 선언하지 않는다.
- params 가 없는 화면은 `undefined` 로 적는다.
- 이 타입은 공용 타입 폴더에 두어, 화면과 훅이 `src/app` 을 import 하지 않게 한다.
- 화면 이름은 이 타입의 키를 문자열로 쓰고, 화면 이름을 담는 상수를 따로 만들지 않는다.
- params 에는 JSON 으로 옮길 수 있는 값만 넣고, 함수와 클래스 인스턴스는 넣지 않는다.

출처:

- [React Navigation TypeScript][nav-typescript]
- [React Navigation params][nav-params]
- [React Navigation 문제 해결][nav-troubleshooting]

## 모르는 것

- 화면 안의 데이터와 상태: 그 도메인의 화면과 훅이 맡는다.
- 본 화면에 들어가도 되는지(온보딩, 권한, 동의): 진입 단계가 맡는다.
- 화면 사이를 오가는 순서: 화면과 그 도메인의 훅이 `navigation` 으로 옮긴다.
- `NavigationContainer` 와 내비게이션 테마: provider 묶음과 provider 설정 파일이 맡는다.

## 위아래와 잇는 자리

- 위: 시작 흐름이 진입 단계 컴포넌트의 `children` 으로 화면 스택을 그린다.
- 진입 단계는 조건에 따라 등록하는 화면을 바꾸고, 조건이 바뀌면 `navigate` 없이 다음 화면으로 넘어간다.
- 그래서 조건이 모두 풀린 뒤에야 화면 스택이 그려진다.
- 아래: 화면은 `NativeStackScreenProps` 로 `navigation` 과 `route` 를 받고, `route.params` 를 스스로 읽는다.
- 화면 밖의 훅은 `useNavigation` 에 스택의 타입을 적어 `navigation` 을 얻는다.
- `useNavigation` 에 적은 타입은 실제 스택과 맞는지 검사되지 않으므로 꼭 필요한 곳에만 쓴다.

```tsx
type Props = NativeStackScreenProps<RootStackParamList, "PlaceSearch">;

export function PlaceSearchScreen({ navigation, route }: Props): ReactElement {
  const goBack = (): void => navigation.goBack();
  ...
}
```

```ts
const navigation: NativeStackNavigationProp<RootStackParamList> =
  useNavigation<NativeStackNavigationProp<RootStackParamList>>();
```

출처:

- [React Navigation 로그인 흐름][nav-auth]
- [React Navigation TypeScript][nav-typescript]

## 판단 기준

| 상황                             | 이렇게 한다                                             | 이렇게 하지 않는다                                |
|----------------------------------|---------------------------------------------------------|---------------------------------------------------|
| 새 화면을 더한다                 | param list 에 한 줄, `Stack.Screen` 한 줄을 더한다      | 화면 이름 상수나 등록용 배열을 따로 만든다        |
| 화면에 값을 넘긴다               | `navigate` 의 params 로 넘기고 `route.params` 로 읽는다 | 화면 스택에서 화면에 props 를 넘긴다              |
| 이전 화면에 결과를 돌려준다      | `navigate(이름, params, { merge: true, pop: true })`    | 콜백 함수를 params 에 넣는다                      |
| 같은 화면을 한 번 더 쌓는다      | `push` 를 쓴다                                          | `navigate` 를 쓴다                                |
| 뒤로 가기로 돌아오면 안 된다     | `replace` 로 지금 화면을 바꾼다                         | `navigate` 로 위에 쌓는다                         |
| 흐름을 끝내고 처음 화면으로 간다 | `reset({ index: 0, routes: [{ name: "Home" }] })`       | `navigate` 로 처음 화면을 위에 또 쌓는다          |
| 본 화면 전에 확인할 조건이 있다  | 진입 단계가 조건에 따라 화면을 등록한다                 | 본 화면마다 확인하고 `navigate` 로 보낸다         |
| 스택에 기대는 코드를 테스트한다  | 실제 `NavigationContainer` 와 스택을 띄운다             | `useNavigation` 같은 내비게이션 hook 을 mock 한다 |

- `navigate` 는 이미 그 화면에 있으면 아무 일도 하지 않고, `push` 는 언제나 화면을 하나 더 쌓는다.
- `pop: true` 는 스택에 있는 같은 이름의 화면까지 위의 화면을 걷어 내고, `merge: true` 는 params 를 합친다.

출처:

- [React Navigation 화면 사이 이동][nav-navigating]
- [React Navigation `navigation` 객체][nav-object]
- [React Navigation 스택 동작][nav-stack-actions]
- [React Navigation 테스트][nav-testing]

## 작업 순서

### 쓰는 순서

1. param list 타입에 화면 이름과 params 를 더한다.
2. 화면 컴포넌트를 그 도메인의 `screens` 에 만들고, props 타입을 `NativeStackScreenProps` 로 적는다.
3. 화면 스택 파일에 `Stack.Screen` 한 줄을 더한다.

완료 기준: 타입 검사가 통과하고, 앞 화면에서 `navigate` 로 새 화면에 들어간다.

### 끝내기 전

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
router="src/app/Router.tsx"
[ -f "$router" ] || { echo "실패: $router 가 없어 검사하지 못했다"; exit 1; }
failed=0
logic=$(grep -nE '(^|[^A-Za-z_.])use[A-Z][A-Za-z]*\(|(^|[[:space:]])(let|if|switch)[[:space:](]' "$router")
if [ -n "$logic" ]; then
  echo "들어 있다: 훅, 상태, 조건이 화면 스택 파일에 있다"
  echo "$logic"
  failed=1
fi
props=$(grep -nE '^export function [A-Za-z]+\([^)]' "$router")
if [ -n "$props" ]; then
  echo "들어 있다: 화면 스택 컴포넌트가 props 를 받는다"
  echo "$props"
  failed=1
fi
callback=$(grep -nE 'component=\{(\(|function)|</Stack\.Screen>' "$router")
if [ -n "$callback" ]; then
  echo "들어 있다: inline 함수나 render callback 으로 건 화면이 있다"
  echo "$callback"
  failed=1
fi
outside=$(grep -nE "^import .* from [\"']\.\./" "$router" | grep -vE "from [\"']\.\./(common|[A-Za-z]+/screens)/")
if [ -n "$outside" ]; then
  echo "들어 있다: 도메인의 screens 와 공용 코드 밖에서 가져온 것이 있다"
  echo "$outside"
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

- 공용 코드의 폴더가 `src/common` 이 아니면 `common` 을 그 폴더로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                          | 어긋나는 규칙                                     |
|---------------------------------------------------------------|---------------------------------------------------|
| 화면 스택 컴포넌트에 훅, 상태, 조건문, props 가 있다          | 화면 스택은 화면을 등록하기만 한다                |
| `component` 에 inline 함수를 넘기거나 render callback 을 쓴다 | 화면은 `component` 로 걸고 props 를 넘기지 않는다 |
| `Stack` 을 컴포넌트 안에서 만든다                             | `Stack` 은 모듈 최상위에서 한 번 만든다           |
| 화면 스택 안에 다른 스택을 등록한다                           | 본 화면은 스택 하나에 나란히 등록한다             |
| 화면 스택이 도메인의 훅, 서비스, 저장을 import 한다           | 도메인의 `screens` 와 공용 코드만 가져온다        |
| param list 를 `interface` 로 선언한다                         | param list 는 `type` 으로 선언한다                |
| 화면 이름을 담는 상수나 등록용 배열이 따로 있다               | 화면 이름은 param list 한 곳에만 적는다           |
| params 에 함수나 클래스 인스턴스를 넣는다                     | JSON 으로 옮길 수 있는 값만 넣는다                |
| 본 화면이 들어가기 전 조건을 확인하고 `navigate` 로 보낸다    | 들어가기 전 조건은 진입 단계가 맡는다             |
| 테스트가 `useNavigation` 같은 내비게이션 hook 을 mock 한다    | 실제 `NavigationContainer` 와 스택을 띄운다       |

[nav-native-stack]: https://reactnavigation.org/docs/7.x/native-stack-navigator
[nav-hello]: https://reactnavigation.org/docs/7.x/hello-react-navigation
[nav-screen]: https://reactnavigation.org/docs/7.x/screen
[nav-auth]: https://reactnavigation.org/docs/7.x/auth-flow
[nav-nesting]: https://reactnavigation.org/docs/7.x/nesting-navigators#best-practices-when-nesting
[nav-typescript]: https://reactnavigation.org/docs/7.x/typescript
[nav-params]: https://reactnavigation.org/docs/7.x/params
[nav-troubleshooting]: https://reactnavigation.org/docs/7.x/troubleshooting
[nav-navigating]: https://reactnavigation.org/docs/7.x/navigating
[nav-object]: https://reactnavigation.org/docs/7.x/navigation-object
[nav-stack-actions]: https://reactnavigation.org/docs/7.x/stack-actions
[nav-testing]: https://reactnavigation.org/docs/7.x/testing
