---
name: layer-domain-components
description: >-
  React Native 앱 도메인 폴더의 컴포넌트(`src/<도메인>/components/`)와 그 옆 스타일 파일의 작성 규칙.
  props 로 받은 값을 그리고, 상태 enum 으로 불러오는 중과 실패를 그리고, 목록, 접근성, 컴포넌트 테스트를 쓰는 법을 정한다.
  화면 조각과 그 테스트를 쓰거나 고치거나 리뷰할 때 사용한다.
  "컴포넌트 추가", "카드 만들기", "화면이 비어 있다", "실패 화면", "목록 그리기", "접근성", "테스트 추가" 요청에도 사용한다.
applies-to: [react-native]
---

# 컴포넌트

도메인 하나의 화면 조각을 그린다.  
목록, 카드, 시트, 버튼처럼 사용자가 보고 누르는 것을 맡는다.  
컴포넌트는 화면이 props 로 넘긴 값과 콜백을 받아 그리기만 한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-screens** - 화면, **layer-domain-api** - 요청과 판단, **ts-react** - props 의 타입

## 한눈에

- 맡는 파일: `src/<도메인>/components/` 의 컴포넌트(`<이름>.tsx`)와 그 옆 스타일 파일(`<이름>.styles.ts`).
- 하는 일: props 로 받은 값으로 목록, 카드, 시트, 버튼을 그리고, 불러오는 중과 실패도 그린다.
- 꼭 지킬 것:
  - 컴포넌트는 상태를 갖지 않고, 그릴 값과 콜백을 props 로 받는다.
  - 컴포넌트는 조회, 요청, 기기 저장, 화면 이동을 하지 않는다.
  - 훅은 그 컴포넌트가 어디에 놓이든 스스로 해야 하는 일(광고, 지도, 애니메이션)에만 부른다.
  - 무엇을 그릴지는 props 로 받은 상태 enum 으로 고른다.
  - 화면의 문장은 `enums` 의 문구로 적고, 오류 객체의 `message` 를 그리지 않는다.
  - 스타일은 컴포넌트 옆 `.styles.ts` 에 둔다.

파일 이름과 컴포넌트 이름은 예시이고, 적용한 저장소의 이름을 쓴다.  
아래 예시 가운데 일부는 props 와 태그를 줄여 적었다.

## 맡는 파일

### 컴포넌트 파일

파일 하나는 컴포넌트 하나를 내보낸다.

```tsx
interface Props {
  place: Place;
  distance: string;
  onPress: () => void;
}

export function PlaceResultRow({ place, distance, onPress }: Props): ReactElement {
  const hasDistance: boolean = distance.length > 0;

  return (
    <TouchableOpacity
      onPress={onPress}
      accessibilityRole="button"
      activeOpacity={PRESSED_OPACITY}
      style={styles.resultRow}
    >
      <Text style={styles.resultName}>{place.name}</Text>
      {hasDistance ? <Text style={styles.resultDistance}>{distance}</Text> : <></>}
    </TouchableOpacity>
  );
}
```

- 그릴 값은 props 로 받고, 사용자가 누른 일은 props 로 받은 콜백으로 올려 보낸다.
- 열림과 닫힘 같은 상태도 props 로 받고(`visible`), 컴포넌트 안에 `useState` 를 두지 않는다.
- 값 하나를 표시용으로 바꾸는 함수는 컴포넌트가 `services` 나 `lib` 에서 바로 부른다.
- 그 파일에서만 쓰는 작은 컴포넌트는 내보내지 않고 같은 파일의 최상위에 둔다.
- 컴포넌트 안에서 컴포넌트를 정의하지 않는다.
- 글자는 반드시 `Text` 안에 적는다.
- 조건에 따라 그리거나 숨길 때는 양쪽이 모두 태그인 삼항을 쓰고, 그리지 않는 쪽에는 `<></>` 를 적는다.
- `&&` 로 그리지 않는다.
- 렌더 중에 props 로 받은 값을 고치지 않는다.

출처:

- [React 컴포넌트 정의를 겹치지 않기][react-nesting]
- [React 조건부 렌더링][react-conditional]
- [React Native `Text`][rn-text]
- [React 컴포넌트를 순수하게][react-pure]

### 상태별로 그리기

불러오는 중, 실패, 빈 결과, 결과 있음은 그 값을 그리는 컴포넌트가 직접 그린다.  
무엇을 그릴지는 훅과 서비스가 정한 상태 enum 을 props 로 받아 고른다.

```tsx
export function PlaceResults({ results, searchStatus, onRetry, onPick }: Props): ReactElement {
  switch (searchStatus) {
    case PlaceSearchStatus.SEARCHING:
      return (
        <View style={styles.stateBox}>
          <ActivityIndicator size="small" color={colors.primary} />
          <Text style={styles.stateDescription}>{PlaceSearchLabel.SEARCHING}</Text>
        </View>
      );
    case PlaceSearchStatus.FAILED:
      return <PlaceSearchFailure title={PlaceSearchLabel.FAILED_TITLE} onRetry={onRetry} />;
    case PlaceSearchStatus.FOUND:
      return <FoundPlaces results={results} onPick={onPick} />;
    case PlaceSearchStatus.NOT_FOUND:
      return <Text style={styles.stateDescription}>{PlaceSearchLabel.NOT_FOUND_DESCRIPTION}</Text>;
    default: {
      const missed: never = searchStatus;
      return missed;
    }
  }
}
```

- 상태는 `switch` 로 가르고, `default` 에서 `never` 로 빠진 상태를 검사한다.
- 불러오는 중에는 도는 표시만 두지 않고 읽을 글자도 함께 둔다.
- 실패에는 실패 문장과 다시 시도 버튼을 그리고, 버튼은 props 로 받은 콜백을 부른다.
- 실패 문장은 `enums` 의 문구에서 고르고, 오류 객체의 `message` 를 그리지 않는다.
- `isLoading`, `isError`, `data` 를 따로 받아 컴포넌트에서 조합하지 않는다.

### 훅을 부르는 컴포넌트

컴포넌트가 훅을 부르는 것은 그 컴포넌트가 어디에 놓이든 스스로 해야 하는 일뿐이다.

```tsx
export function AdBanner(): ReactElement {
  const banner: AdBannerState = useAdBanner();

  switch (banner.status) {
    case AdBannerStatus.HIDDEN:
      return <></>;
    case AdBannerStatus.PLACEHOLDER:
      return <Text style={styles.placeholderText}>{AdBannerLabel.PLACEHOLDER}</Text>;
    ...
  }
}
```

- 광고 불러오기, 지도 WebView 와 주고받기, 애니메이션, 링크 복사, 안전 영역 값 읽기가 여기에 든다.
- 화면의 데이터와 흐름(조회 결과, 고른 값, 다음 화면)은 훅으로 얻지 않고 props 로 받는다.
- 컴포넌트는 `useQuery`, `useNavigation`, `useRoute` 를 부르지 않는다.
- 컴포넌트는 `api` 를 import 하지 않는다.

### 목록

```tsx
const rows: ReactElement[] = [];
for (const place of results) {
  rows.push(<PlaceResultRow key={getPlaceKey(place)} place={place} onPress={() => onPick(place)} />);
}
```

- `key` 는 데이터를 구분하는 값(id, 종류)으로 준다.
- 배열 index 는 줄이 끼거나 빠지거나 순서가 바뀌지 않는 목록(단계 점, 뼈대 막대)에만 쓴다.
- 목록의 한 줄이 몇 줄을 넘거나 조건이 들어가면 이름 붙인 컴포넌트로 뺀다.
- 거르기, 정렬, 합계 같은 목록 계산은 `services` 가 하고, 컴포넌트는 그릴 목록을 받는다.
- `ScrollView` 는 자식을 한 번에 모두 그리므로, 길어질 수 있는 목록은 `FlatList` 를 쓴다.

출처:

- [React 목록 렌더링][react-lists]
- [React Native `ScrollView`][rn-scrollview]

### 접근성

- 누르는 것에는 `accessibilityRole="button"` 을 준다.
- 글자가 없는 버튼(아이콘 버튼, 배경을 눌러 닫기)에는 `accessibilityLabel` 을 준다.
- 제목에는 `accessibilityRole="header"` 를, 실패 안내에는 `accessibilityRole="alert"` 를 준다.
- 누를 수 없는 상태는 `disabled` 와 `accessibilityState` 로 함께 알린다.
- 꾸미기만 하는 조각은 `accessibilityElementsHidden` 과 `importantForAccessibility` 로 읽기에서 뺀다.
- `Modal` 에는 `onRequestClose` 를 주어 Android 의 뒤로 가기로 닫히게 한다.
- `Modal` 안의 내용에는 `accessibilityViewIsModal` 을 주어 뒤의 화면을 읽지 않게 한다.

출처:

- [React Native 접근성][rn-accessibility]
- [React Native `Modal`][rn-modal]

### 스타일 파일

색, 크기, 배치, 여백은 컴포넌트 옆 `<이름>.styles.ts` 의 `StyleSheet.create` 에 쓴다.

```ts
export const KIND_STYLES: Record<ButtonKind, ButtonKindStyle> = {
  [ButtonKind.ACCENT]: { container: styles.accent, text: styles.accentText, iconColor: colors.onPrimaryText },
  [ButtonKind.DANGER]: { container: styles.danger, text: styles.dangerText, iconColor: colors.white },
};

export function getButtonStyle(kindStyle: ButtonKindStyle, disabled: boolean): StyleProp<ViewStyle> {
  if (disabled) {
    return [styles.base, kindStyle.container, styles.disabled];
  }
  return [styles.base, kindStyle.container];
}
```

- `.tsx` 의 `style` 에는 `styles.x`, `.styles.ts` 의 값, `getXStyle(...)` 호출만 적는다.
- `.tsx` 의 `style` 에 객체, 배열, 화살표 함수를 직접 적지 않는다.
- 종류에 따라 모양이 바뀌면 `.styles.ts` 에 enum 을 키로 하는 스타일 표를 둔다.
- 상태나 실행 중에 계산되는 값에 따라 모양이 바뀌면 `.styles.ts` 의 `getXStyle(값)` 이 스타일을 고른다.
- 누르는 동안 투명해지는 효과는 `TouchableOpacity` 의 `activeOpacity` 로 낸다.
- 아이콘 크기처럼 모양을 정하는 숫자는 `.styles.ts` 나 컴포넌트 파일 최상위의 상수로 둔다.
- 스타일 이름이 우연히 같아도 역할이 다르면 컴포넌트마다 따로 둔다.
- 뜻과 값이 모두 같고 함께 바뀌는 값만 공용 토큰 모듈로 올린다.

출처:

- [React Native `StyleSheet`][rn-stylesheet]
- [React Native `TouchableOpacity`][rn-touchable]

## 모르는 것

- params: 컴포넌트는 `route` 를 읽지 않고, 무엇을 그릴지는 props 로 받는다.
- 화면 이동: 누른 일을 콜백으로 올리고, 어디로 갈지는 화면이 정한다.
- 서버 요청과 기기 저장: 컴포넌트는 `api` 를 import 하지 않는다.
- 목록 계산과 업무 판단: `services` 가 계산한 값을 받아 그린다.
- 다른 도메인의 `hooks`, `services`, `api`, `lib`: 다른 도메인은 `components`, `types`, `enums` 로만 가져온다.

## 위아래와 잇는 자리

- 위: 화면이 훅을 불러 받은 값과 콜백을 props 로 넘긴다.
- 옆: 다른 컴포넌트를 가져와 그 안에 그린다.
- 아래: 같은 도메인의 `hooks`(스스로 해야 하는 일), `services`, `lib`, `types`, `enums` 를 가져온다.

## 렌더를 줄일 때

- `memo`, `useMemo`, `useCallback` 은 Profiler 로 느린 컴포넌트를 확인한 뒤에만 더한다.
- `memo` 는 부모 때문에 생기는 렌더만 건너뛰고, 자기 상태나 읽는 Context 가 바뀌어 생기는 렌더는 막지 않는다.
- `memo` 로 감싼 컴포넌트에 렌더마다 새로 만드는 함수나 객체를 넘기면 비교는 늘 "다르다"가 된다.
- `memo` 가 없으면 코드가 동작하지 않는다면, 감싸기 전에 그 원인을 먼저 고친다.

출처:

- [React `memo`][react-memo]

## 판단 기준

| 상황                                        | 이렇게 한다                                   | 이렇게 하지 않는다                         |
|---------------------------------------------|-----------------------------------------------|--------------------------------------------|
| 컴포넌트에 조회 결과가 필요하다             | 화면이 훅을 불러 props 로 넘긴다              | 컴포넌트 안에 `useQuery` 를 쓴다           |
| 시트나 창을 열고 닫는다                     | `visible` 과 닫는 콜백을 props 로 받는다      | 컴포넌트 안 `useState` 에 열림 상태를 둔다 |
| 거리나 날짜 하나를 꾸며 그린다              | 컴포넌트가 `services` 의 표시용 함수를 부른다 | 그 호출 하나로 훅 파일을 만든다            |
| 광고처럼 어디에 놓여도 스스로 불러와야 한다 | 컴포넌트가 자기 훅을 부른다                   | 쓰는 화면마다 훅을 불러 props 로 넘긴다    |
| 한 컴포넌트가 두 가지를 그린다              | 둘로 나눈다                                   | 한 컴포넌트에 분기로 둔다                  |
| 그리는 것을 한 문장으로 말할 수 있다        | 길어도 나누지 않는다                          | 줄 수만 보고 나눈다                        |
| 변형마다 설정 props 가 붙는다               | 안에 들어갈 태그를 props 로 받는다            | 설정 props 를 계속 더한다                  |
| 두 도메인이 같은 조각을 쓴다                | 업무를 모르는 조각이면 공용 컴포넌트로 올린다 | 한쪽을 복사해 조금 고친다                  |
| 종류에 따라 색과 크기가 바뀐다              | `.styles.ts` 의 스타일 표에서 고른다          | `.tsx` 에 종류별 조건을 적는다             |
| 렌더가 느려 보인다                          | Profiler 로 잰 뒤에 고친다                    | 재지 않고 `memo` 로 감싼다                 |

## 테스트

- 테스트는 저장소가 정한 자리에 둔다(예: `__tests__/<도메인>/components/<이름>.test.tsx`).
- 컴포넌트에 props 를 넘겨 그린 뒤, 사용자가 보는 결과(문장, 버튼의 상태)와 불린 콜백을 검사한다.
- 요소는 `accessibilityLabel`, `accessibilityRole` 처럼 사용자가 만나는 속성으로 찾는다.
- 테스트 하나는 한 가지만 검사하고, 컴포넌트 안의 값 같은 내부는 검사하지 않는다.
- 새 테스트는 검사하는 줄을 잠깐 꺼서 실패하는지 한 번 확인한 뒤 되돌린다.
- 훅을 부르는 컴포넌트는 그 훅이 기대는 기기 모듈을 대신 넣고, 훅은 진짜 코드를 돌린다.

```tsx
it("버튼을 누르면 맞는 핸들러를 부른다", () => {
  const onPrimary: jest.Mock = jest.fn();
  let renderer: ReactTestRenderer | undefined;

  act(() => {
    renderer = create(<ConfirmSheet visible title="삭제할까요?" primaryText="삭제" onPrimary={onPrimary} />);
  });
  act(() => renderer?.root.findByProps({ accessibilityLabel: "삭제", accessibilityRole: "button" }).props.onPress());

  expect(onPrimary).toHaveBeenCalledTimes(1);
});
```

## 작업 순서

### 쓰는 순서

1. 컴포넌트가 그릴 값과 올려 보낼 콜백을 props 타입으로 먼저 적는다.
2. 그릴 상태가 여럿이면 상태 enum 을 `enums` 에 두고, 상태를 정하는 판단은 `services` 에 둔다.
3. 스타일 파일을 만들고, 컴포넌트는 불러오는 중, 실패, 빈 결과, 결과 있음을 모두 그린다.
4. 화면이 훅을 불러 받은 값을 이 컴포넌트에 넘긴다.

완료 기준: 컴포넌트가 상태를 갖지 않고, 조회와 화면 이동을 직접 하지 않는다.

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
# 적용한 저장소의 컴포넌트 폴더로 바꾼다
components=$(ls -d src/*/components 2>/dev/null)
[ -n "$components" ] || { echo "실패: 컴포넌트 폴더가 없어 검사하지 못했다"; exit 1; }
failed=0
report() {
  if [ -n "$2" ]; then
    echo "들어 있다: $1"
    echo "$2"
    failed=1
  fi
}
find_in() {
  grep -rnE "$1" $components --include='*.tsx'
}
report "컴포넌트가 상태나 부수 효과를 직접 갖는다" \
  "$(find_in '(^|[^A-Za-z_.])use(State|Effect|LayoutEffect|Reducer)[(<]')"
report "컴포넌트가 조회, 화면 이동, params 읽기를 한다" \
  "$(find_in '(^|[^A-Za-z_.])use(Query|Mutation|QueryClient|Navigation|Route)[(<]')"
report "컴포넌트가 api 를 import 한다" \
  "$(find_in "from [\"'][./]+([A-Za-z]+/)?api/")"
report "컴포넌트가 다른 도메인의 hooks, services, lib 를 가져온다" \
  "$(find_in "from [\"']\.\./\.\./[A-Za-z]+/(hooks|services|lib)/" | grep -v '/common/')"
report "컴포넌트의 style 에 객체, 배열, 화살표 함수가 있다" \
  "$(find_in 'style=\{[[({]|StyleSheet')"
report "태그를 && 로 그린다" \
  "$(find_in '&& ?(<|\()')"
report "컴포넌트 안에서 컴포넌트를 정의한다" \
  "$(find_in '^[[:space:]]+function [A-Z]')"
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

- 공용 코드의 폴더가 `src/common` 이 아니면 `/common/` 을 그 폴더로 바꾼다.
- 오류 객체의 `message` 를 그리는지는 명령으로 가릴 수 없어, 실패를 그리는 곳을 눈으로 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                       | 어긋나는 규칙                            |
|------------------------------------------------------------|------------------------------------------|
| 컴포넌트에 `useState`, `useEffect` 가 있다                 | 컴포넌트는 상태를 갖지 않는다            |
| 컴포넌트에 `useQuery`, `useNavigation`, `useRoute` 가 있다 | 조회, 이동, params 는 화면과 훅이 맡는다 |
| 컴포넌트가 `api` 를 import 한다                            | 요청과 저장은 훅과 `services` 가 부른다  |
| 컴포넌트가 목록을 거르거나 정렬하거나 합친다               | 목록 계산은 `services` 가 한다           |
| `isLoading`, `isError`, `data` 를 따로 받아 조합한다       | 상태 enum 하나로 받는다                  |
| 오류 객체의 `message` 를 화면에 그린다                     | 화면에는 `enums` 의 문구만 그린다        |
| 불러오는 중이나 실패를 그리지 않아 화면이 비어 있다        | 상태마다 그릴 것을 둔다                  |
| 바뀌는 목록에 `key={index}` 를 준다                        | `key` 는 데이터를 구분하는 값으로 준다   |
| 컴포넌트 안에서 컴포넌트를 정의한다                        | 컴포넌트는 파일 최상위에 둔다            |
| `{count && <A />}` 처럼 `&&` 로 그린다                     | 양쪽이 태그인 삼항을 쓴다                |
| 글자를 `Text` 밖에 적는다                                  | 글자는 `Text` 안에 적는다                |
| 아이콘 버튼에 `accessibilityLabel` 이 없다                 | 글자가 없는 버튼에는 이름을 준다         |
| `Modal` 에 `onRequestClose` 가 없다                        | Android 의 뒤로 가기로 닫히게 한다       |
| `.tsx` 의 `style` 에 객체, 배열, 화살표 함수가 있다        | 스타일은 `.styles.ts` 에 둔다            |
| 잰 기록 없이 `memo`, `useCallback`, `useMemo` 를 더한다    | Profiler 로 잰 뒤에만 감싼다             |

[react-nesting]: https://react.dev/learn/your-first-component#nesting-and-organizing-components
[react-conditional]: https://react.dev/learn/conditional-rendering
[react-pure]: https://react.dev/learn/keeping-components-pure
[react-lists]: https://react.dev/learn/rendering-lists
[react-memo]: https://react.dev/reference/react/memo
[rn-text]: https://reactnative.dev/docs/text
[rn-scrollview]: https://reactnative.dev/docs/scrollview
[rn-accessibility]: https://reactnative.dev/docs/accessibility
[rn-modal]: https://reactnative.dev/docs/modal
[rn-stylesheet]: https://reactnative.dev/docs/stylesheet
[rn-touchable]: https://reactnative.dev/docs/touchableopacity
