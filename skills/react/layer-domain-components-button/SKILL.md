---
name: layer-domain-components-button
description: >-
  React Native 앱에서 버튼과 누르는 것을 쓰는 규칙.
  공용 `Button` 으로 그리는 법, 모양이 다른 누르는 것에 역할과 이름을 붙이는 법, `onPress` 에 넘길 것, 누를 수 없게 막는 법을 정한다.
  버튼, 아이콘 버튼, 누르는 행이나 카드를 쓰거나 고치거나 리뷰할 때 사용한다.
  "버튼 추가", "아이콘 버튼", "onPress", "누르는 View", "두 번 눌린다", "비활성 버튼" 요청에도 사용한다.
applies-to: [react-native]
---

# 버튼

누르는 것을 어떤 컴포넌트와 이름으로 그리고, 누를 때 하는 일을 어디에 두는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-components** - 컴포넌트와 스타일 파일, **layer-domain-screens** - 화면

## 한눈에

- 맡는 파일: 공용 버튼(`Button`, `BackButton`)을 쓰는 곳과, 누르는 것을 직접 그리는 화면과 컴포넌트.
- 꼭 지킬 것:
  - 글자가 있는 버튼은 공용 `Button` 으로 그리고, 기본 모양을 펼친 뒤 바꿀 값만 적는다.
  - 뒤로 가기는 공용 `BackButton` 으로 그린다.
  - 모양이 다른 누르는 것(행, 카드, 아이콘 버튼)은 `TouchableOpacity` 나 `Pressable` 로 그리고 역할을 붙인다.
  - 글자가 없는 누르는 것에는 `accessibilityLabel` 로 이름을 붙인다.
  - `onPress` 에는 props 로 받은 콜백이나 훅이 준 함수를 넘기고, 그 안에서 요청이나 저장을 직접 하지 않는다.
  - 누를 수 없는 때는 `disabled` 로 막고, 그 값은 훅과 서비스가 정한다.

## 맡는 일

### 누를 때 하는 일

버튼이 하는 일은 셋이고, 어느 것인지 먼저 가린다.

| 버튼이 하는 일                   | 예                        | `onPress` 에 넘기는 것                         |
|----------------------------------|---------------------------|------------------------------------------------|
| 화면 상태만 바꾼다               | 다음 단계, 시트 닫기      | 그 상태를 가진 훅이 준 함수                    |
| 다른 화면으로 간다               | 뒤로 가기, 검색 열기      | 화면이 `navigation` 으로 만든 함수             |
| 서버 데이터나 기기 저장을 바꾼다 | 집 주소 저장, 공유 보내기 | 훅이 준 함수. 훅이 `services` 를 불러 처리한다 |

- 컴포넌트는 누른 일을 props 로 받은 콜백으로 올려 보내고, 무엇을 할지는 화면과 훅이 정한다.
- `onPress` 안에서 요청 함수나 기기 저장 함수를 직접 부르지 않는다.
- 요청 본문이나 저장할 값을 만드는 계산은 `services` 가 하고, 누르는 쪽은 넘기기만 한다.
- `onPress` 에는 이름 있는 함수를 그대로 넘긴다.
- 화살표 함수는 인자를 넣어 불러야 할 때만 쓴다(`onPress={() => onPick(place)}`).
- 비동기 함수는 `() => void save()` 로 감싸, 돌려받은 Promise 를 쓰지 않는다는 것을 드러낸다.
- 진행 중에 다시 누른 것은 그 일을 하는 훅이 버린다.
- 진행 중이라는 것을 보여야 하면 훅이 준 값으로 버튼을 `disabled` 로 막는다.

```tsx
// 피할 형태 - 컴포넌트가 누를 때 저장할 값을 만들고 저장 함수를 직접 부른다
<Button {...BASIC_BUTTON} label={HomeSetupLabel.SAVE} onPress={() => void writeHomeAddress({ ...place, detail })} />

// 이렇게 쓴다 - 화면이 훅이 준 함수를 넘기고, 누를 수 있는지도 값으로 받는다
<Button {...BASIC_BUTTON} label={HomeSetupLabel.SAVE} onPress={onSave} disabled={!canSave} />
```

```ts
// 훅이 진행 중에 다시 누른 것을 버린다
const save = async (): Promise<void> => {
  if (isSavingRef.current) {
    return;
  }

  isSavingRef.current = true;
  try {
    await saveHomeAddress(pick, detail, onSaved);
  } finally {
    isSavingRef.current = false;
  }
};
```

### 공용 버튼

글자가 있는 버튼은 공용 `Button` 으로 그린다.

```tsx
<Button {...BASIC_BUTTON} label={ShareSheetLabel.SEND} onPress={onSend} disabled={isLinkPreparing} />
<Button {...BASIC_BUTTON} label={ShareSheetLabel.LATER} kind={ButtonKind.TEXT} onPress={onLater} />
<Button
  {...BASIC_BUTTON}
  label={PlaceSearchLabel.RETRY}
  kind={ButtonKind.SECONDARY}
  icon={IconName.REFRESH}
  onPress={onRetry}
/>
```

- 기본 모양(`BASIC_BUTTON`)을 먼저 펼치고, 그 뒤에 `label`, `onPress` 와 바꿀 값만 적는다.
- 종류는 enum 으로 고른다: 주된 동작, 보조 동작, 위험한 동작, 글자만 있는 동작.
- 새 모양이 필요하면 enum 에 종류를 더하고 버튼의 스타일 표에 한 줄을 더한다.
- 쓰는 곳에서 버튼의 스타일을 덮어쓰지 않는다.
- 공용 `Button` 은 역할, 이름, 비활성 상태를 스스로 알리므로, 쓰는 곳에서 접근성 속성을 다시 달지 않는다.
- 뒤로 가기는 공용 `BackButton` 으로 그리고, 화면이 `navigation.goBack` 을 넘긴다.
- React Native 의 `Button` 은 모양을 거의 바꿀 수 없어 쓰지 않는다.

출처:

- [React Native `Button`][rn-button]

### 직접 그리는 누르는 것

검색 창 모양의 버튼, 목록의 행, 카드, 아이콘 버튼처럼 공용 `Button` 과 모양이 다르면 직접 그린다.

```tsx
<TouchableOpacity
  onPress={clearKeyword}
  accessibilityRole="button"
  accessibilityLabel={PlaceSearchLabel.CLEAR_KEYWORD}
  activeOpacity={PRESSED_OPACITY}
  style={styles.barButton}
>
  <Icon name={IconName.CLOSE} size={CLEAR_ICON_SIZE} color={colors.textDim} />
</TouchableOpacity>
```

- 누르는 동안 투명해져야 하면 `TouchableOpacity` 에 `activeOpacity` 를 주어 그린다.
- 그 효과가 필요 없으면(배경을 눌러 닫기, 체크, 고르는 카드) `Pressable` 로 그린다.
- `Pressable` 의 `style` 에 `pressed` 를 받는 함수를 적지 않는다.
- 누르면 동작하는 것에는 `accessibilityRole="button"` 을 준다.
- 켜고 끄는 것에는 `checkbox` 를, 여럿 가운데 하나를 고르는 것에는 `radio` 를 주고, 지금 상태를 `accessibilityState` 로 알린다.
- 글자가 없거나 글자만으로 뜻이 모자라면 `accessibilityLabel` 로 이름을 붙인다.
- 누르는 영역은 공용 토큰의 최소 크기보다 작지 않게 하고, 그릴 자리가 작으면 `hitSlop` 으로 넓힌다.
- 누르는 것 안에 누르는 것을 넣지 않는다.
- `View` 에 터치 이벤트를 달아 누르는 것을 만들지 않는다.

출처:

- [React Native `Pressable`][rn-pressable]
- [React Native `TouchableOpacity`][rn-touchable]
- [React Native 접근성][rn-accessibility]

```tsx
// 피할 형태 - View 에 터치 이벤트를 달았고, 아이콘만 있는데 역할과 이름이 없다
<View onTouchEnd={clearKeyword}>
  <Icon name={IconName.CLOSE} size={CLEAR_ICON_SIZE} color={colors.textDim} />
</View>
```

## 스타일

- 버튼의 색, 크기, 여백은 그 컴포넌트 옆 `.styles.ts` 에 둔다.
- 종류에 따라 바뀌는 모양은 `.styles.ts` 의 스타일 표가, 비활성 모양은 `getXStyle(값)` 이 고른다.
- `.tsx` 의 `style` 에 객체, 배열, 화살표 함수를 직접 적지 않는다.

## 판단 기준

| 상황                                 | 이렇게 한다                                       | 이렇게 하지 않는다                       |
|--------------------------------------|---------------------------------------------------|------------------------------------------|
| 글자가 있는 버튼이다                 | 공용 `Button` 에 기본 모양을 펼쳐 그린다          | `TouchableOpacity` 로 버튼을 다시 만든다 |
| 버튼의 모양이 하나 더 필요하다       | enum 에 종류를 더하고 스타일 표에 한 줄을 더한다  | 쓰는 곳에서 스타일을 덮어쓴다            |
| 누르면 요청이나 저장을 한다          | 훅이 준 함수를 넘긴다                             | `onPress` 안에서 요청 함수를 직접 부른다 |
| 요청 본문을 만들어야 한다            | `services` 가 만들고 누르는 쪽은 넘기기만 한다    | 컴포넌트 안에서 본문을 만든다            |
| 두 번 누르면 두 번 실행된다          | 그 일을 하는 훅이 진행 중에 다시 누른 것을 버린다 | 컴포넌트에 누름 횟수 상태를 둔다         |
| 조건이 맞을 때만 누를 수 있다        | 서비스가 정한 값으로 `disabled` 를 준다           | 누른 뒤에 조건을 검사해 조용히 무시한다  |
| 아이콘만 있는 버튼이다               | `accessibilityLabel` 로 이름을 붙인다             | 아이콘만 두고 이름을 붙이지 않는다       |
| 누르는 자리가 작다                   | `hitSlop` 으로 누르는 영역을 넓힌다               | 작은 채로 둔다                           |
| 행 전체와 그 안의 버튼을 따로 누른다 | 두 누르는 것을 나란히 둔다                        | 누르는 행 안에 버튼을 넣는다             |

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
[ -d src ] || { echo "실패: src 가 없어 검사하지 못했다"; exit 1; }
failed=0
count() {
  grep -rnE "$1" src --include='*.tsx' | wc -l
}
buttons=$(count '<Button($|[[:space:]])')
basics=$(count '\{\.\.\.BASIC_BUTTON\}')
if [ "$buttons" -ne "$basics" ]; then
  echo "어긋난다: Button 은 ${buttons}곳인데 기본 모양을 펼친 곳은 ${basics}곳이다"
  failed=1
fi
touchables=$(count '<TouchableOpacity')
opacities=$(count 'activeOpacity=')
if [ "$touchables" -ne "$opacities" ]; then
  echo "어긋난다: TouchableOpacity 는 ${touchables}곳인데 activeOpacity 는 ${opacities}곳이다"
  failed=1
fi
for file in $(grep -rlE '<(TouchableOpacity|Pressable)' src --include='*.tsx'); do
  pressables=$(grep -cE '<(TouchableOpacity|Pressable)' "$file")
  roles=$(grep -c 'accessibilityRole=' "$file")
  if [ "$roles" -lt "$pressables" ]; then
    echo "들어 있다: $file 에 역할이 없는 누르는 것이 있다"
    failed=1
  fi
done
other=$(grep -rnE 'onTouchEnd|onStartShouldSetResponder|TouchableWithoutFeedback|TouchableHighlight' \
  src --include='*.tsx')
if [ -n "$other" ]; then
  echo "들어 있다: View 의 터치 이벤트나 다른 Touchable 로 만든 누르는 것이 있다"
  echo "$other"
  failed=1
fi
builtin=$(grep -rnE "import \{[^}]*\bButton\b[^}]*\} from [\"']react-native[\"']" src)
if [ -n "$builtin" ]; then
  echo "들어 있다: React Native 의 Button 을 쓴다"
  echo "$builtin"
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

- 기본 모양 상수의 이름이 `BASIC_BUTTON` 이 아니면 그 이름으로 바꾼다.
- 아이콘 버튼에 이름이 있는지, 누르는 것이 겹쳤는지는 명령으로 가릴 수 없어 눈으로 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                        | 어긋나는 규칙                                    |
|-------------------------------------------------------------|--------------------------------------------------|
| `onPress` 안에서 요청 함수를 부르거나 요청 본문을 만든다    | 요청은 훅과 `services` 가 맡는다                 |
| 글자가 있는 버튼을 `TouchableOpacity` 로 다시 만들었다      | 글자가 있는 버튼은 공용 `Button` 이다            |
| `Button` 에 기본 모양을 펼치지 않았다                       | 기본 모양을 펼친 뒤 바꿀 값만 적는다             |
| `accessibilityRole` 이 없는 `TouchableOpacity`, `Pressable` | 누르는 것에는 역할을 붙인다                      |
| 이름 없는 아이콘 버튼                                       | 글자가 없으면 `accessibilityLabel` 을 준다       |
| `View` 에 터치 이벤트를 달아 누르게 했다                    | 누르는 것은 `TouchableOpacity`, `Pressable` 이다 |
| 누르는 것 안에 누르는 것이 있다                             | 누르는 것을 겹치지 않는다                        |
| 진행 중에 다시 누르면 같은 일이 두 번 실행된다              | 훅이 진행 중에 다시 누른 것을 버린다             |
| 누를 수 없는 버튼이 눌리고 아무 일도 일어나지 않는다        | `disabled` 로 막는다                             |
| `Pressable` 의 `style` 에 `pressed` 함수가 있다             | 누르는 효과는 `activeOpacity` 로 낸다            |

[rn-button]: https://reactnative.dev/docs/button
[rn-pressable]: https://reactnative.dev/docs/pressable
[rn-touchable]: https://reactnative.dev/docs/touchableopacity
[rn-accessibility]: https://reactnative.dev/docs/accessibility
