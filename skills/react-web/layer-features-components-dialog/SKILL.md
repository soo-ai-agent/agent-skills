---
name: layer-features-components-dialog
description: >-
  기능 폴더의 컴포넌트에서 창(Dialog)을 쓰는 규칙. 창 하나를 여는 버튼, 창, 창 안 내용 세 파일로 나누는 법, 열림 상태와
  입력값을 두는 자리, 저장과 실패 문장, 수정 창의 초기값, 삭제 확인 창을 정한다. 작성/수정/삭제 창을 쓰거나 고치거나
  리뷰할 때 사용한다. "창 만들기", "다이얼로그", "모달", "창을 여는 버튼", "닫아도 입력값이 남는다" 요청에도 사용한다.
applies-to: [react-web]
---

# 창

창 하나를 어떤 파일로 나누고, 열림 상태와 입력값을 어디에 두는지 정한다.

## 한눈에

- 맡는 파일: `<동작>-<자원>-dialog-button`, `<동작>-<자원>-dialog`, `<동작>-<자원>-dialog-content`
- 꼭 지킬 것:
  - 창은 여는 버튼, 창, 창 안 내용 세 파일로 나눈다.
  - 입력값을 effect 로 비우거나 채우지 않는다.

## 맡는 일

### 세 파일로 나눈다

창 하나는 이름의 앞부분이 같은 세 파일로 둔다.

- `<동작>-<자원>-dialog-button`: 여는 버튼이다.  
  버튼만 그리고 창 컴포넌트로 감싼다.  
  이름에 `dialog` 가 있어, 누르면 바로 동작하는 버튼과 파일 이름으로 구분된다.
- `<동작>-<자원>-dialog`: 창이다.  
  `children` 으로 받은 버튼을 Trigger 에 넣고 창 라이브러리의 Root, Trigger, 창 안 내용을 조립한다.  
  열림 상태를 `useState` 로 갖는다.
- `<동작>-<자원>-dialog-content`: 창 안 내용이다.  
  Content 와 그 안의 입력 칸, 버튼을 그린다.  
  입력값과 저장은 이 컴포넌트의 hook 에 둔다.  
  저장 요청이 입력값을 함께 쓰기 때문이다.

출처: [Radix Dialog][dialog] (Anatomy 와 controlled 사용)

```tsx
// 피할 형태 - create-post-button.tsx 가 창의 틀(Root, Trigger, 열림 상태)까지 갖는다
<Dialog.Root open={open} onOpenChange={setOpen}>
  <Dialog.Trigger asChild>
    <Button type="button">{t("posts.create")}</Button>
  </Dialog.Trigger>
  <CreatePostDialogContent onClose={() => setOpen(false)} />
</Dialog.Root>

// 이렇게 쓴다 - create-post-dialog-button.tsx 는 버튼만 그리고 창 컴포넌트로 감싼다
export function CreatePostDialogButton(): JSX.Element {
  ...
  return (
    <CreatePostDialog>
      <Button type="button">{t("posts.create")}</Button>
    </CreatePostDialog>
  );
}

// create-post-dialog.tsx 는 받은 버튼을 Trigger 에 넣고, 열렸을 때만 창 안 내용을 그린다
export function CreatePostDialog({ children }: { children: ReactNode }): JSX.Element {
  const [open, setOpen] = useState<boolean>(false);
  return (
    <Dialog.Root open={open} onOpenChange={setOpen}>
      <Dialog.Trigger asChild>{children}</Dialog.Trigger>
      {open ? <CreatePostDialogContent onClose={() => setOpen(false)} /> : <></>}
    </Dialog.Root>
  );
}
```

버튼 누르기 말고 다른 것(단축키, 확인이 끝난 뒤 닫기)도 창을 여닫으면, 그것을 아는 쪽이 상태를 갖는다.  
창은 그 상태를 `open`, `onOpenChange` 로 받는다.

```tsx
// 버튼 말고 단축키도 창을 연다 - 여는 쪽이 열림 상태를 갖고 창에 open, onOpenChange 를 넘긴다
<CancelPostEditDialog open={open} onOpenChange={setOpen}>
  <Button type="button">{t("common.cancel")}</Button>
</CancelPostEditDialog>
```

### 입력값과 저장

- 입력값은 창 안 내용(그 컴포넌트나 그것이 부르는 hook)이 갖는다.  
  입력값이 있는 창은 열렸을 때만 창 안 내용을 그린다.  
  그리지 않을 때는 `null` 이 아니라 빈 Fragment `<></>` 를 돌려준다.  
  창이 닫히면 내용과 그 hook 이 사라지고, 입력값도 함께 사라진다.  
  그래서 열고 닫을 때 값을 비우는 코드가 필요 없다.
- 저장은 창 안 내용의 hook 이 `useMutation` 으로 보낸다.  
  hook 은 성공하면 캐시를 다시 받고 성공을 알리며, 실패하면 실패 값을 돌려준다.  
  창의 실패는 토스트가 아니라 창 안 문장으로만 보인다.  
  창은 컴포넌트가 `mutate()` 에 넘긴 `onSuccess` 로 닫는다.  
  요청 함수는 오류를 잡지 않는다.
- 수정 창은 고칠 대상을 props 로 받아 hook 에 넘긴다.  
  hook 은 그 대상을 입력값 `useState` 의 초기값으로 쓴다.  
  창을 다시 열면 내용이 새로 그려지고, 초기값도 다시 정해진다.

출처: [TanStack Query Mutations][mutations]

```tsx
// 피할 형태 - 창 안 내용이 저장 요청을 직접 보낸다. 입력 칸 하나를 고칠 때도 저장 흐름을 함께 읽어야 한다
export function CreatePostDialogContent({ onClose }: { onClose: () => void }): JSX.Element {
  const [form, setForm] = useState<CreatePostForm>({ title: "", body: "" });
  const create = useMutation({ mutationFn: createPost, onSuccess: onClose });
  ...
}

// 이렇게 쓴다 - 입력값과 저장은 hook 이 갖고, 창 안 내용은 hook 이 준 값을 그리기만 한다
export function CreatePostDialogContent({ onClose }: { onClose: () => void }): JSX.Element {
  const dialog: CreatePostDialogContentView = useCreatePostDialogContent(onClose);
  ...
}
```

```tsx
// 피할 형태 - 열고 닫을 때 effect 로 입력값을 비운다
useEffect(() => {
  if (!open) {
    setForm({ title: "", body: "" });
  }
}, [open]);

// 이렇게 쓴다 - 입력값은 창 안 내용의 hook 에 둔다. 창이 닫히면 내용을 그리지 않으므로 hook 과 함께 사라진다
const [form, setForm] = useState<CreatePostForm>({ title: "", body: "" });
```

```tsx
// 피할 형태 - 수정 창이 props 를 effect 로 입력값에 복사한다. 한 박자 늦게 맞고 렌더가 한 번 더 돈다
useEffect(() => {
  setForm({ title: post.title, body: post.body });
}, [post]);

// 이렇게 쓴다 - hook 이 받은 게시글을 초기값으로 쓴다. 창을 열 때마다 내용이 새로 그려지며 다시 정해진다
const [form, setForm] = useState<UpdatePostForm>({ title: post.title, body: post.body });
```

```tsx
// 피할 형태 - 오류 객체의 message 를 그린다. 서버 내부 문구가 사용자에게 보인다
{update.isError ? <p>{update.error.message}</p> : <></>}

// 이렇게 쓴다 - hook 이 오류에 맞는 문장 키를 고르고, 컴포넌트는 그 키를 번역해 그린다
// dialog.state 는 상태마다 필요한 값만 가진다: Idle | Pending | Failed(failureKey)
{dialog.state.status === SaveStatus.Failed ? <p role="alert">{t(dialog.state.failureKey)}</p> : <></>}
```

### 삭제 확인 창

- 삭제처럼 되돌릴 수 없는 동작은 확인 창을 거친다.  
  확인 버튼은 요청이 끝날 때까지 창을 닫지 않는다.  
  실패하면 창 안에 실패 문장을 그려야 하기 때문이다.

출처: [Radix Alert Dialog][alert-dialog]

```tsx
// 피할 형태 - AlertDialog.Action 은 누르는 즉시 창을 닫아 실패 문장을 보여 줄 수 없다
<AlertDialog.Action onClick={deletion.remove}>{t("posts.delete")}</AlertDialog.Action>

// 이렇게 쓴다 - 보통 버튼으로 두어 요청이 끝날 때까지 창을 남기고, 실패하면 창 안에 문장을 그린다
// deletion.state 는 상태마다 필요한 값만 가진다: Idle | Pending | Failed(failureKey)
{deletion.state.status === DeleteStatus.Failed ? <p role="alert">{t(deletion.state.failureKey)}</p> : <></>}
<Button type="button" disabled={deletion.state.status === DeleteStatus.Pending} onClick={deletion.remove}>
  {t("posts.delete")}
</Button>
```

## 스타일

색, 크기, 배치, 여백은 그 컴포넌트 옆 CSS 모듈 파일(`<파일 이름>.module.css`)에 쓴다.
TSX 에는 무엇을 그리는지만 남긴다.
모양을 고칠 때 CSS 파일만 열면 되고, 그리는 코드를 고칠 때 스타일 코드를 함께 읽지 않아도 된다.

- `className` 에는 CSS 모듈 클래스 하나만 준다(`className={styles.item}`).
  클래스 이름은 모양이 아니라 역할로 짓는다(`.grayText` 가 아니라 `.hint`).
- `style` 속성, 클래스를 여러 개 이어 쓴 문자열, `cn()`, `clsx()` 를 쓰지 않는다.
- 상태에 따라 모양이 바뀌면 상태를 `data-*`, `aria-*` 속성으로 넘기고, CSS 가 그 속성을 보고 모양을 고른다.
- 실행 중에 계산되는 값(막대 폭, 색)도 `style` 에 넣지 않는다.
  SVG 속성(`<rect width="40%">`, `fill`)이나 `data-*` 속성으로 넘긴다.

```tsx
// 피할 형태 - 모양과 상태 분기가 TSX 에 섞여 있다
<li className={cn("flex gap-2 px-3", isSelected && "bg-muted")}>

// 이렇게 쓴다 - 상태만 속성으로 넘긴다. CSS 의 .item[data-selected="true"] 가 배경을 정한다
<li className={styles.item} data-selected={isSelected}>
```

## 판단 기준

| 상황                         | 이렇게 한다                                                    | 이렇게 하지 않는다                          |
|------------------------------|----------------------------------------------------------------|---------------------------------------------|
| 작성 창과 수정 창이 비슷하다 | 창마다 파일과 hook 을 둔다. 수정 창은 초기값을 props 로 받는다 | 모드 prop 하나로 두 창을 한 컴포넌트에 둔다 |
| 저장이 실패할 수 있다        | hook 이 실패 값을 돌려주고 컴포넌트가 창 안에 문장을 그린다    | 요청 함수 안에서 `try/catch` 로 삼킨다      |

## 끝내기 전 검사

```bash
F=src/features
# 버튼 파일이 창의 Root 를 직접 그리지 않는지
grep -rln 'Dialog.Root' $F/*/components | grep -- '-button\.tsx$'
# 창을 여는 버튼 파일 이름이 -dialog-button 으로 끝나는지
grep -rlE 'from "[^"]+-dialog"' $F/*/components | grep -- '-button\.tsx$' | grep -v -- '-dialog-button\.tsx$'
```

- 두 명령 모두 아무것도 출력하지 않아야 한다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                           | 어긋나는 규칙                               |
|----------------------------------------------------------------|---------------------------------------------|
| 버튼 파일이 `Dialog.Root` 나 `Dialog.Trigger` 를 그린다        | Root 와 Trigger 는 창 파일이 그린다         |
| 창을 여는 버튼 파일 이름이 `-dialog-button` 으로 끝나지 않는다 | 여는 버튼은 창 이름에 `-button` 을 붙인다   |
| `useEffect` 로 창의 입력값을 비우거나 채운다                   | 입력값은 창 안 `useState` 초기값으로 정한다 |
| 삭제 확인 버튼이 누르는 즉시 창을 닫는다                       | 실패하면 창 안에 문장을 그린다              |
| TSX 에 `style` 속성, 이어 쓴 클래스 문자열, `cn()` 이 있다     | 스타일은 CSS 모듈 파일에 둔다               |

[dialog]: https://www.radix-ui.com/primitives/docs/components/dialog
[mutations]: https://tanstack.com/query/latest/docs/framework/react/guides/mutations
[alert-dialog]: https://www.radix-ui.com/primitives/docs/components/alert-dialog
