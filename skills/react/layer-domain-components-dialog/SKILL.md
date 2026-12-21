---
name: layer-domain-components-dialog
description: >-
  React Native 앱에서 창(확인 창, 시트, 알림)을 쓰는 규칙.
  공용 확인 창과 도메인의 창 컴포넌트를 `Modal` 로 그리는 법, 열림 상태를 두는 자리, 닫는 길, 알림 도구로 띄우는 안내를 정한다.
  확인 창, 아래에서 올라오는 시트, 알림을 쓰거나 고치거나 리뷰할 때 사용한다.
  "창 만들기", "모달", "확인 창", "시트", "알림 띄우기", "뒤로 가기로 안 닫힌다", "닫아도 입력값이 남는다" 요청에도 사용한다.
applies-to: [react-native]
---

# 창

사용자에게 묻거나 알리는 창을 무엇으로 그리고, 열림 상태를 어디에 두는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-components** - 컴포넌트, **layer-domain-components-button** - 버튼

## 한눈에

- 맡는 파일: `Modal` 로 그리는 창 컴포넌트, 열림 상태를 갖는 훅, 공용 알림 도구(`notify`)를 부르는 곳.
- 꼭 지킬 것:
  - 글과 버튼 두 개로 묻는 확인은 공용 확인 창(`ConfirmSheet`)으로 그린다.
  - 창 컴포넌트는 열림 상태를 갖지 않고, `visible` 과 닫는 콜백을 props 로 받는다.
  - 열림 상태는 훅이 갖고, 화면이 창에 넘긴다.
  - `Modal` 에는 `onRequestClose` 를 주고, 취소 버튼과 같은 함수로 닫는다.
  - 한 줄 안내와 시스템 확인 창은 공용 알림 도구로 띄우고, `Alert` 를 직접 부르지 않는다.
  - 입력값을 effect 로 비우거나 채우지 않는다.

파일 이름과 컴포넌트 이름은 예시이고, 적용한 저장소의 이름을 쓴다.

## 맡는 일

### 무엇으로 띄울지 고른다

| 보여 줄 것                                   | 쓰는 것                    |
|----------------------------------------------|----------------------------|
| 한 줄 안내(실패, 준비 중)                    | 공용 알림 도구의 안내 함수 |
| 훅이나 서비스 안에서 답을 기다려야 하는 확인 | 공용 알림 도구의 확인 함수 |
| 화면 위에서 글과 버튼 두 개로 묻는 확인      | 공용 확인 창               |
| 글과 버튼 말고 다른 내용이 있는 창           | 그 도메인의 창 컴포넌트    |

- 같은 모양의 확인 창을 도메인마다 다시 만들지 않는다.
- 되돌릴 수 없거나 위험한 동작(안내 끝내기, 긴급 전화)은 확인 창을 거친다.

### 열림 상태

열림 상태는 훅이 갖고, 화면이 창에 `visible` 과 닫는 함수를 넘긴다.

```ts
export interface ConfirmOpen {
  isOpen: boolean;
  open: () => void;
  close: () => void;
}

export function useConfirmOpen(): ConfirmOpen {
  const [isOpen, setIsOpen] = useState<boolean>(false);

  const open: () => void = useCallback((): void => setIsOpen(true), []);
  const close: () => void = useCallback((): void => setIsOpen(false), []);

  return { isOpen, open, close };
}
```

```tsx
const exitConfirm: ConfirmOpen = useConfirmOpen();
const closeAndExit = (): void => {
  exitConfirm.close();
  exit();
};

return (
  <View style={styles.root}>
    <BackButton onPress={exitConfirm.open} iconSize={BackIconSize.ON_MAP} />
    <ConfirmSheet
      visible={exitConfirm.isOpen}
      title={NavigationExitMessages.TITLE}
      body={NavigationExitMessages.BODY}
      primaryText={NavigationExitMessages.LEAVE}
      secondaryText={NavigationExitMessages.STAY}
      primaryKind={ButtonKind.DANGER}
      onPrimary={closeAndExit}
      onSecondary={exitConfirm.close}
      onClose={exitConfirm.close}
    />
  </View>
);
```

- 화면은 창마다 열림 상태 훅을 하나씩 부른다.
- 창을 여는 버튼에는 그 훅의 `open` 을 넘긴다.
- 다른 일의 결과로 열리는 창은 그 일을 하는 훅이 열림 값과 답하는 함수를 함께 돌려준다.
- 확인을 누른 뒤 할 일이 있으면 화면이 "닫고 그 일을 하는" 함수를 만들어 넘긴다.
- 창은 화면의 맨 아래에 모아 그리고, 늘 그려 둔 채 `visible` 로 여닫는다.
- 창 컴포넌트 안에 `useState` 로 열림 상태를 두지 않는다.

### 창 컴포넌트

```tsx
export function ConfirmSheet({ visible, title, body, primaryText, onPrimary, onClose }: Props): ReactElement {
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}>
      <View style={styles.backdrop}>
        <View style={styles.dialog} accessibilityViewIsModal>
          <Text style={styles.title} accessibilityRole="header">{title}</Text>
          <Text style={styles.body}>{body}</Text>
          <Button {...BASIC_BUTTON} label={primaryText} onPress={onPrimary} />
        </View>
      </View>
    </Modal>
  );
}
```

- 창은 `Modal` 로 그리고 `visible`, `transparent`, `animationType`, `onRequestClose` 를 준다.
- `onRequestClose` 는 Android 의 뒤로 가기 버튼을 누르면 불리므로, 취소와 같은 함수를 넘긴다.
- 답을 꼭 받아야 하는 창은 닫는 일을 "거절"로 처리하는 함수를 넘긴다.
- 배경을 눌러 닫게 하려면 배경에 누르는 것을 두고 역할과 이름을 붙인다.
- 창의 내용에는 `accessibilityViewIsModal` 을 주고, 제목에는 `accessibilityRole="header"` 를 준다.
- 아래에서 올라오는 창은 공용 시트로 감싸고, 안전 영역의 아래 값만큼 띄운다.
- 창 안의 버튼은 공용 `Button` 으로 그리고, 위험한 동작에는 위험 종류를 고른다.
- 창의 문장은 `enums` 의 문구로 적는다.

출처:

- [React Native `Modal`][rn-modal]
- [React Native 접근성][rn-accessibility]

```tsx
// 피할 형태 - 창이 열림 상태를 갖고, 뒤로 가기로 닫을 길이 없다
export function ExitConfirm({ onExit }: Props): ReactElement {
  const [isOpen, setIsOpen] = useState<boolean>(false);
  return (
    <Modal visible={isOpen} transparent>
      ...
    </Modal>
  );
}
```

### 입력값이 있는 창

- 입력값은 그 창을 여는 화면의 훅이 갖고, 창은 값과 바꾸는 함수를 props 로 받는다.
- 닫을 때 입력값을 버려야 하면 닫는 함수가 입력값도 함께 처음으로 되돌린다.
- `visible` 을 보는 effect 로 입력값을 비우지 않는다.
- 고칠 대상을 받아 여는 창은 여는 함수가 그 대상을 입력값의 처음 값으로 넣는다.
- props 를 effect 로 입력값에 복사하지 않는다.
- 저장은 훅이 준 함수로 하고, 실패는 훅이 상태나 알림으로 알린다.

출처:

- [React Effect 가 필요 없는 경우][react-no-effect]

```tsx
// 피할 형태 - 닫힐 때 effect 로 입력값을 비운다
useEffect((): void => {
  if (!isOpen) {
    setDetail("");
  }
}, [isOpen]);

// 이렇게 쓴다 - 닫는 함수가 입력값도 함께 되돌린다
const close = (): void => {
  setIsOpen(false);
  setDetail("");
};
```

### 알림 도구

한 줄 안내와 시스템 확인 창은 공용 알림 도구로 띄운다.

```ts
const isConfirmed: boolean = await notify.confirm({
  title: UpdateMessages.RECOMMEND_TITLE,
  body: UpdateMessages.RECOMMEND_BODY,
  confirmText: UpdateMessages.RECOMMEND_CONFIRM,
  cancelText: UpdateMessages.RECOMMEND_LATER,
  isDanger: false,
});
```

- `Alert` 와 `ToastAndroid` 는 공용 알림 도구 안에서만 부른다.
- 알림 도구는 훅과 서비스가 부르고, 화면과 컴포넌트는 부르지 않는다.
- Android 와 iOS 의 차이(토스트와 알림 창)는 알림 도구가 가르고, 부르는 쪽은 플랫폼을 보지 않는다.
- 확인 함수는 `Promise<boolean>` 을 돌려주고, 창 밖을 눌러 닫은 것도 `false` 로 끝낸다.
- 안내의 종류가 새로 필요하면 알림 도구에 함수를 더한다.
- 알림의 문장은 `enums` 의 문구로 적고, 오류 객체의 `message` 를 넘기지 않는다.

출처:

- [React Native `Alert`][rn-alert]
- [React Native `ToastAndroid`][rn-toast]

## 스타일

- 창의 색, 크기, 여백은 그 컴포넌트 옆 `.styles.ts` 에 둔다.
- 안전 영역의 아래 값처럼 실행 중에 정해지는 값은 `.styles.ts` 의 `getXStyle(값)` 이 스타일로 바꾼다.
- `.tsx` 의 `style` 에 객체, 배열, 화살표 함수를 직접 적지 않는다.

## 판단 기준

| 상황                              | 이렇게 한다                                       | 이렇게 하지 않는다                           |
|-----------------------------------|---------------------------------------------------|----------------------------------------------|
| 글과 버튼 두 개로 묻는다          | 공용 확인 창에 문장과 함수를 넘긴다               | 도메인에 확인 창을 새로 만든다               |
| 창에 주소나 링크 같은 내용이 있다 | 그 도메인에 창 컴포넌트를 만든다                  | 공용 확인 창에 설정 props 를 더한다          |
| 버튼 말고 다른 것도 창을 연다     | 그것을 아는 훅이 열림 값과 함수를 돌려준다        | 창이 스스로 열림 조건을 검사한다             |
| 확인을 누르면 다음 일을 한다      | 화면이 닫고 그 일을 하는 함수를 넘긴다            | 창 컴포넌트가 다음 일을 직접 한다            |
| 훅 안에서 사용자의 답이 필요하다  | 알림 도구의 확인 함수를 기다린다                  | 훅에서 `Alert` 를 직접 부른다                |
| 동작이 실패했다                   | 훅이나 서비스가 알림 도구로 알린다                | 컴포넌트가 오류의 `message` 를 그린다        |
| 작성 창과 수정 창이 비슷하다      | 창마다 컴포넌트를 두고 처음 값을 여는 쪽이 넣는다 | 모드 props 하나로 두 창을 한 컴포넌트에 둔다 |

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
# 적용한 저장소의 공용 알림 도구 파일로 바꾼다
notify="src/common/lib/notify.ts"
[ -d src ] || { echo "실패: src 가 없어 검사하지 못했다"; exit 1; }
failed=0
for file in $(grep -rl '<Modal' src --include='*.tsx'); do
  modals=$(grep -c '<Modal' "$file")
  closes=$(grep -c 'onRequestClose=' "$file")
  if [ "$closes" -lt "$modals" ]; then
    echo "들어 있다: $file 의 Modal 에 onRequestClose 가 없다"
    failed=1
  fi
  if ! grep -q 'accessibilityViewIsModal' "$file"; then
    echo "들어 있다: $file 의 창 내용에 accessibilityViewIsModal 이 없다"
    failed=1
  fi
  if grep -qE '(^|[^A-Za-z_.])use(State|Effect)[(<]' "$file"; then
    echo "들어 있다: $file 의 창이 상태나 effect 를 갖는다"
    failed=1
  fi
done
direct=$(grep -rnE 'Alert\.alert|ToastAndroid' src --include='*.ts' --include='*.tsx' | grep -v "^$notify:")
if [ -n "$direct" ]; then
  echo "들어 있다: 알림 도구 밖에서 Alert 나 ToastAndroid 를 부른다"
  echo "$direct"
  failed=1
fi
upper=$(grep -rnE '(^|[^A-Za-z_.])notify\.' src/*/screens src/*/components --include='*.tsx' 2>/dev/null)
if [ -n "$upper" ]; then
  echo "들어 있다: 화면이나 컴포넌트가 알림 도구를 부른다"
  echo "$upper"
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

- 알림 도구의 이름이 `notify` 가 아니면 그 이름으로 바꾼다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                | 어긋나는 규칙                      |
|-----------------------------------------------------|------------------------------------|
| 창 컴포넌트가 `useState` 로 열림 상태를 갖는다      | 열림 상태는 훅이 갖는다            |
| `Modal` 에 `onRequestClose` 가 없다                 | Android 의 뒤로 가기로 닫히게 한다 |
| 글과 버튼만 있는 확인 창을 도메인에 새로 만들었다   | 공용 확인 창으로 그린다            |
| 훅, 서비스, 컴포넌트가 `Alert.alert` 를 직접 부른다 | 알림은 공용 알림 도구로 띄운다     |
| 화면이나 컴포넌트가 알림 도구를 부른다              | 알림 도구는 훅과 서비스가 부른다   |
| `useEffect` 로 창의 입력값을 비우거나 채운다        | 여닫는 함수가 입력값을 함께 정한다 |
| 되돌릴 수 없는 동작이 확인 없이 바로 실행된다       | 확인 창을 거친다                   |
| 창의 내용에 `accessibilityViewIsModal` 이 없다      | 뒤의 화면을 읽지 않게 한다         |
| 알림이나 창에 오류 객체의 `message` 를 그린다       | 문장은 `enums` 의 문구로 적는다    |

[rn-modal]: https://reactnative.dev/docs/modal
[rn-accessibility]: https://reactnative.dev/docs/accessibility
[rn-alert]: https://reactnative.dev/docs/alert
[rn-toast]: https://reactnative.dev/docs/toastandroid
[react-no-effect]: https://react.dev/learn/you-might-not-need-an-effect
