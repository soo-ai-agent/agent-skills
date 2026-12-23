---
name: layer-domain-screens
description: >-
  React Native 앱의 화면 파일(`src/<도메인>/screens`)과 그 옆 스타일 파일의 작성 규칙.
  화면 이름 하나에 화면 파일 하나를 두고, params 를 읽고, 훅을 불러 받은 값을 컴포넌트에 넘겨 그리는 법을 정한다.
  화면 추가, params 읽기, 여러 도메인의 훅과 컴포넌트를 한 화면에 잇기, 화면 스타일을 쓰거나 고치거나 리뷰할 때 사용한다.
  "화면 추가", "화면 만들기", "params 읽기", "두 기능을 한 화면에", "화면이 길다", "스타일 분리" 요청에도 사용한다.
applies-to: [react-native]
---

# 화면

화면은 화면 이름 하나를 맡는 컴포넌트다.  
화면은 받은 params 를 읽고, 필요한 훅을 불러, 받은 값을 컴포넌트에 props 로 넘겨 그린다.  
화면 파일은 `src/app` 이 아니라 그 도메인의 `screens` 폴더에 있다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-app-router** - 화면 등록과 이동, **code-conventions** - 계층과 스타일 파일

## 한눈에

- 맡는 파일: 화면 파일(`src/<도메인>/screens/<이름>Screen.tsx`)과 그 옆 스타일 파일(`<이름>Screen.styles.ts`).
- 하는 일: params 를 읽고, 훅을 부르고, 받은 값을 컴포넌트에 넘겨 그린다.
- 꼭 지킬 것:
  - 화면 이름 하나에 화면 파일 하나를 둔다.
  - params 는 화면이 읽고, 컴포넌트와 훅은 `route` 를 읽지 않는다.
  - 화면은 받은 값을 그리기만 하고, 판단은 서비스에, 상태와 부수 효과는 훅에 둔다.
  - 화면은 서버 요청과 기기 저장을 직접 부르지 않는다.
  - 훅끼리는 서로 부르지 않고, 화면이 훅을 각각 불러 결과를 인자로 넘긴다.
  - 스타일은 화면 옆 `.styles.ts` 에 두고, `.tsx` 에는 무엇을 그리는지만 남긴다.

파일 이름과 화면 이름은 예시이고, 적용한 저장소의 이름을 쓴다.

## 맡는 파일

### 화면 파일

화면 이름 하나에 화면 파일 하나를 둔다.  
화면 스택 파일이 이 컴포넌트를 `Stack.Screen` 의 `component` 로 건다.

```tsx
type Props = NativeStackScreenProps<RootStackParamList, "Arrived">;

export function ArrivalScreen({ navigation, route }: Props): ReactElement {
  const walkResult: WalkResultTexts = getWalkResultTexts(route.params);
  const goHome = (): void => navigation.reset({ index: 0, routes: [{ name: "Home" }] });
  const leave: () => void = useArrivalEnd(goHome);

  return (
    <SafeAreaView style={styles.root} edges={["top", "bottom"]}>
      <Text style={styles.title} accessibilityRole="header">{ArrivalLabel.TITLE}</Text>
      <Text style={styles.resultValue}>{walkResult.duration}</Text>
      <Button {...BASIC_BUTTON} label={ArrivalLabel.GO_HOME} onPress={leave} />
    </SafeAreaView>
  );
}
```

- 스택에 등록된 화면은 `NativeStackScreenProps` 로 `navigation` 과 `route` 를 받는다.
- 스택에 등록되지 않는 화면(진입 단계의 화면)은 필요한 값과 끝났을 때 부를 콜백을 props 로 받는다.
- `route.params` 는 화면이 읽어 서비스, 훅, 컴포넌트에 값으로 넘긴다.
- 컴포넌트는 `useRoute` 를 부르지 않는다.
- 다른 화면으로 가는 일은 화면이 `navigation` 으로 하거나, 이동 함수를 만들어 훅에 넘긴다.
- 값을 고르거나 바꾸는 판단은 서비스의 순수 함수에 두고, 화면은 그 함수를 불러 결과만 쓴다.
- 화면은 `useState`, `useEffect`, `useRef` 를 직접 쓰지 않고, 상태와 부수 효과는 훅이 갖는다.
- 화면의 함수 본문에는 로그, 요청 같은 부수 효과를 두지 않는다.
- 안전 영역은 `react-native-safe-area-context` 의 `SafeAreaView` 와 `edges`, `useSafeAreaInsets` 로 정한다.
- React Native 의 `SafeAreaView` 는 더는 쓰지 않는 컴포넌트라 쓰지 않는다.

출처:

- [React Navigation `route` 객체][nav-route]
- [React Navigation TypeScript][nav-typescript]
- [React 컴포넌트를 순수하게][react-pure]
- [react-native-safe-area-context `SafeAreaView`][safe-area-view]
- [React Native `SafeAreaView`][rn-safeareaview]

### 여러 도메인을 한 화면에 잇기

두 도메인이 한 화면에 필요하면 화면이 둘을 가져와 잇는다.  
아래 예시는 컴포넌트의 props 를 줄여 적었다.

```tsx
export function HomeScreen(): ReactElement {
  const userLocation: UserLocation = useUserLocation();
  const homeMap: HomeMap = useHomeMap(userLocation);
  const recents: RecentPlace[] = useRecentDestinations();
  const homeRecents: RecentPlace[] = getHomeRecents(recents);

  return (
    <View style={styles.root}>
      <KakaoMapView {...BASIC_MAP} center={homeMap.center} markers={homeMap.markers} />
      <HomeSheet recents={homeRecents} />
    </View>
  );
}
```

- 화면이 필요한 훅을 각각 부르고, 한 훅의 결과가 다른 훅에 필요하면 인자로 넘긴다.
- 다른 도메인의 `components` 와 `hooks` 는 화면만 가져온다.
- 다른 도메인의 `services`, `api`, `lib` 는 화면도 가져오지 않는다.
- 컴포넌트는 화면이 넘긴 값과 콜백을 props 로 받아 그린다.
- 그 컴포넌트 안에서만 쓰는 일(광고, 지도, 애니메이션)의 훅은 컴포넌트가 직접 부른다.
- 화면이 보여 주는 대상이 바뀌어 입력값을 버려야 하면 그 컴포넌트에 `key` 를 준다.

출처:

- [React `key` 로 상태 초기화][react-key]

```tsx
// 피할 형태 - 화면이 상태를 갖고 요청을 직접 보내며, 받은 데이터를 화면에서 가공한다
export function PlaceSearchScreen(): ReactElement {
  const [keyword, setKeyword] = useState<string>("");
  const places: UseQueryResult<Place[]> = useQuery({ queryKey: ["places", keyword], queryFn: findPlaces });
  const nearPlaces: Place[] = (places.data ?? []).filter((place: Place): boolean => place.distance < 500);
  ...
}
```

### 스타일 파일

색, 크기, 배치, 여백은 화면 옆 `<이름>Screen.styles.ts` 의 `StyleSheet.create` 에 쓴다.  
모양을 고칠 때는 스타일 파일만 열고, 그리는 코드를 고칠 때는 스타일 코드를 함께 읽지 않는다.

- `.tsx` 의 `style` 에는 `styles.x`, `.styles.ts` 의 값, `getXStyle(...)` 호출만 적는다.
- `.tsx` 의 `style` 에 객체, 배열, 화살표 함수를 직접 적지 않는다.
- 상태나 실행 중에 계산되는 값에 따라 모양이 바뀌면 `.styles.ts` 의 `getXStyle(값)` 이 스타일을 고르거나 합친다.
- 누르는 동안 투명해지는 효과는 `TouchableOpacity` 의 `activeOpacity` 로 내고, `style` 에는 평소 스타일만 준다.
- 아이콘 크기처럼 모양을 정하는 숫자도 `.styles.ts` 의 상수로 둔다.
- 스타일 이름은 모양이 아니라 역할로 짓는다(`grayText` 가 아니라 `hint`).
- 스타일 배열에서는 뒤에 적은 스타일이 앞의 것을 덮는다.

출처:

- [React Native `StyleSheet`][rn-stylesheet]
- [React Native 스타일][rn-style]
- [React Native `TouchableOpacity`][rn-touchable]

```tsx
// 피할 형태 - 모양을 고르는 코드가 TSX 에 섞여 있다
<KakaoMapView style={[styles.mapFill, { bottom: insets.mapBottom }]} />
<Pressable style={({ pressed }) => [styles.searchButton, pressed && styles.pressed]} />

// 이렇게 쓴다 - TSX 는 스타일 파일의 값과 함수만 부른다
<KakaoMapView style={getMapStyle(insets.mapBottom)} />
<TouchableOpacity activeOpacity={PRESSED_OPACITY} style={styles.searchButton} />
```

```ts
export function getMapStyle(bottom: number): StyleProp<ViewStyle> {
  return [styles.mapFill, { bottom }];
}
```

## 모르는 것

- 서버 요청과 기기 저장: 훅과 그 아래 계층이 맡는다.
- 판단과 계산: 서비스의 순수 함수가 맡는다.
- 자신이 스택에 어떻게 등록되는지, 처음 화면인지: 화면 스택 파일이 맡는다.
- 본 화면에 들어가기 전 조건(온보딩, 권한, 동의): 진입 단계가 맡는다.
- 다른 화면의 코드: 다른 화면으로는 화면 이름과 params 만 넘긴다.

## 위아래와 잇는 자리

- 위: 화면 스택 파일이 화면을 `component` 로 걸고, props 를 넘기지 않는다.
- 아래: 컴포넌트에는 값과 콜백을 props 로, 훅에는 인자로 넘긴다.
- 옆: 다른 화면은 import 하지 않고, 스택을 만드는 파일만 화면을 import 한다.

## 판단 기준

| 상황                                  | 이렇게 한다                                               | 이렇게 하지 않는다                           |
|---------------------------------------|-----------------------------------------------------------|----------------------------------------------|
| 새 화면이 생겼다                      | 도메인의 `screens` 에 화면 파일과 스타일 파일을 만든다    | 기존 화면에 화면 이름별 분기를 넣는다        |
| 화면에 다른 도메인의 값이 필요하다    | 화면이 그 도메인의 훅을 불러 결과를 넘긴다                | 자기 도메인의 훅이 다른 도메인의 훅을 부른다 |
| 화면 파일이 길어졌다                  | 조각은 `components`, 판단은 `services`, 상태는 `hooks` 로 | `screens` 폴더에 조각 파일을 쌓는다          |
| 두 화면이 같은 조각을 쓴다            | 도메인의 `components` 나 공용 코드로 내린다               | 다른 화면 파일에서 가져온다                  |
| 이 화면에서만 쓰는 작은 고르기 함수다 | 화면 파일 안에 둔다                                       | 업무 판단이 든 함수를 화면 파일에 남긴다     |
| 값에 따라 모양이 바뀐다               | `.styles.ts` 의 `getXStyle(값)` 을 부른다                 | `.tsx` 의 `style` 에 조건을 적는다           |
| 대상이 바뀌면 입력값을 버려야 한다    | 그 컴포넌트에 `key` 를 준다                               | effect 로 상태를 되돌린다                    |
| params 를 읽는 화면을 테스트한다      | 실제 스택에 화면을 등록해 params 를 넘긴다                | `route` 를 손으로 만들어 넘긴다              |

## 작업 순서

### 쓰기 전

1. 화면이 쓸 훅과 컴포넌트가 이미 있는지 그 도메인과 공용 코드에서 찾는다.

완료 기준: 가져다 쓸 것과 새로 만들 것이 나뉘었다.

### 쓰는 순서

1. param list 타입에 화면 이름과 params 를 더한다.
2. 화면 파일과 스타일 파일을 만든다.
3. 화면 스택 파일에 화면을 등록한다.
4. 화면 테스트를 저장소가 정한 자리에 둔다.

완료 기준: 타입 검사가 통과하고, 앞 화면에서 새 화면으로 들어가면 화면이 그려진다.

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
# 적용한 저장소의 화면 폴더로 바꾼다
screens=$(ls src/*/screens/*.tsx 2>/dev/null)
[ -n "$screens" ] || { echo "실패: 화면 파일이 없어 검사하지 못했다"; exit 1; }
failed=0
report() {
  if [ -n "$2" ]; then
    echo "들어 있다: $1"
    echo "$2"
    failed=1
  fi
}
report "화면이 상태나 부수 효과를 직접 갖는다" \
  "$(grep -nE '(^|[^A-Za-z_.])use(State|Effect|LayoutEffect|Ref|Reducer)[(<]' $screens)"
report "화면이 서버 요청이나 기기 저장을 직접 부른다" \
  "$(grep -nE "from [\"'][^\"']*/api/|(^|[^A-Za-z_.])use(Query|Mutation)[(<]" $screens)"
report "화면이 다른 도메인의 services, api, lib 를 가져온다" \
  "$(grep -nE "from [\"']\.\./\.\./[A-Za-z]+/(services|api|lib)/" $screens | grep -v '/common/')"
report "화면의 style 에 객체, 배열, 화살표 함수가 있다" \
  "$(grep -nE 'style=\{[[({]|StyleSheet' $screens)"
report "화면 밖에서 route 를 읽는다" \
  "$(grep -rnE '(^|[^A-Za-z_.])useRoute[(<]' src --include='*.ts' --include='*.tsx')"
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

- 공용 코드의 폴더가 `src/common` 이 아니면 `/common/` 을 그 폴더로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                      | 어긋나는 규칙                                 |
|-----------------------------------------------------------|-----------------------------------------------|
| 화면에 `useState`, `useEffect`, `useRef` 가 있다          | 상태와 부수 효과는 훅이 갖는다                |
| 화면이 요청 함수, `useQuery`, 기기 저장을 직접 부른다     | 화면은 서버 요청과 기기 저장을 모른다         |
| 화면 본문에서 받은 데이터를 걸러 내거나 계산한다          | 판단은 서비스의 순수 함수에 둔다              |
| 컴포넌트나 훅이 `useRoute` 로 params 를 읽는다            | params 는 화면이 읽는다                       |
| 훅이 다른 도메인의 훅을 부른다                            | 화면이 훅을 각각 불러 결과를 넘긴다           |
| 화면이 다른 도메인의 `services`, `api`, `lib` 를 가져온다 | 다른 도메인은 `components` 와 `hooks` 로 쓴다 |
| 화면이 다른 화면을 import 한다                            | 다른 화면으로는 화면 이름과 params 만 넘긴다  |
| `.tsx` 의 `style` 에 객체, 배열, 화살표 함수가 있다       | 스타일은 `.styles.ts` 에 둔다                 |
| 누르는 동안의 모양을 `pressed` 조건으로 낸다              | `TouchableOpacity` 의 `activeOpacity` 를 쓴다 |
| React Native 의 `SafeAreaView` 를 쓴다                    | `react-native-safe-area-context` 를 쓴다      |
| 테스트가 `route` 를 손으로 만들어 화면에 넘긴다           | 실제 스택에 화면을 등록해 params 를 넘긴다    |

[nav-route]: https://reactnavigation.org/docs/7.x/route-object
[nav-typescript]: https://reactnavigation.org/docs/7.x/typescript
[react-pure]: https://react.dev/learn/keeping-components-pure
[react-key]: https://react.dev/learn/preserving-and-resetting-state#option-2-resetting-state-with-a-key
[safe-area-view]: https://github.com/AppAndFlow/react-native-safe-area-context/blob/main/docs/docs/api/safe-area-view.mdx
[rn-safeareaview]: https://reactnative.dev/docs/safeareaview
[rn-stylesheet]: https://reactnative.dev/docs/stylesheet
[rn-style]: https://reactnative.dev/docs/style
[rn-touchable]: https://reactnative.dev/docs/touchableopacity
