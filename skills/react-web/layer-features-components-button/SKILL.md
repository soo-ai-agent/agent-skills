---
name: layer-features-components-button
description: >-
  기능 폴더의 컴포넌트에서 버튼을 쓰는 규칙. 버튼이 하는 일(화면 상태 바꾸기, 서버 데이터 바꾸기)마다 onClick 에 넘길 것,
  공용 `Button` 으로 그리고 이름을 붙이는 법, 요청 중에 막는 법을 정한다. 버튼을 쓰거나 고치거나 리뷰할 때 사용한다. "버튼 추가", "아이콘 버튼", "onClick",
  "클릭하는 div" 요청에도 사용한다.
applies-to: [react-web]
---

# 버튼

버튼을 누를 때 하는 일을 어디에 두고, 누르는 것을 어떤 태그와 이름으로 그리는지 정한다.

## 한눈에

- 맡는 파일: 누르면 바로 동작하는 버튼(예: `publish-post-button`).  
  창을 여는 버튼(`-dialog-button`)은 창의 세 파일에 속한다.
- 꼭 지킬 것:
  - 화면 상태만 바꾸는 버튼은 그 상태를 가진 쪽의 함수를 쓴다. 자기 상태면 `useState` 의 setter 를 바로 쓴다.
  - 서버 데이터를 바꾸는 버튼만 `useMutation` 을 거친다. 요청 본문은 `utils/` 함수가 만든다.
  - 누르는 것은 공용 `Button` 으로 그린다.  
    아이콘만 있는 버튼은 `aria-label` 을 단다.
  - 요청이 진행 중이면 `disabled` 로 막는다.

## 맡는 일

버튼이 하는 일은 셋이다. 어느 것인지 먼저 가린다.

| 버튼이 하는 일       | 예 (대시보드)            | `onClick` 에 넘기는 것                        |
|----------------------|--------------------------|-----------------------------------------------|
| 화면 상태만 바꾼다   | 편집 시작, 편집 취소     | 그 상태를 가진 쪽의 함수                      |
| 창을 연다            | 위젯 추가, 템플릿        | 없다. 창 스킬을 따른다                        |
| 서버 데이터를 바꾼다 | 레이아웃 저장, 위젯 복사 | `useMutation` 의 함수에 `utils/` 가 만든 본문 |

- 화면 상태만 바꾸는 버튼에는 `useMutation` 을 쓰지 않는다. 그 상태를 가진 쪽의 함수를 쓴다.  
  상태가 그 컴포넌트에만 있으면 `useState` 의 setter 를 바로 쓴다(`onClick={() => setOpen(true)}`).  
  이를 위해 hook 이나 Context 를 새로 만들지 않는다.  
  두 컴포넌트가 같은 상태를 봐야 할 때만 가장 가까운 부모로 올리고, 버튼은 부모가 준 함수를 부른다.
- 서버 데이터를 바꾸는 버튼은 `useMutation` 을 거친다. `onClick` 안에서 fetcher 를 직접 부르지 않는다.  
  같은 요청을 여러 곳이 쓰면 자원 hook(예: `use-publish-post.ts`)에 모으고, 버튼 하나만 쓰면 버튼 안에서 불러도 된다.  
  이미 있는 자원 hook 을 감싸기만 하는 버튼 전용 hook 은 만들지 않는다.
- 요청 본문을 만드는 계산은 `utils/` 함수가 한다.  
  서버 데이터를 바꾸는 버튼의 핸들러는 `utils/` 함수로 요청 본문을 만들어 `useMutation` 의 함수에 넘기기만 한다.  
  본문을 만드는 계산을 핸들러 안에 쓰지 않는다.
- 누르는 것은 공용 `Button`(`@/components/ui/button`), 이동은 링크다.  
  맨 `<button>` 은 라이브러리가 요소에 클래스를 요구할 때만 쓴다(예: 끌기 손잡이).  
  클릭하는 `<div>` 나 표 행의 `onClick` 을 두지 않는다.  
  버튼 안에 버튼이나 링크를 넣지 않는다.
- 아이콘만 있는 버튼은 `aria-label` 을 단다.
- 요청이 진행 중이면 그 요청을 보내는 버튼을 `disabled` 로 막는다.  
  진행 중인지는 요청을 보내는 hook 이 돌려준 값으로 읽는다.

```tsx
// 피할 형태 - onClick 안에서 요청을 보낸다
export function PublishPostButton({ postId }: { postId: string }): JSX.Element {
  ...
  return (
    <Button type="button" onClick={() => void publishPost(postId)}>
      {t("posts.publish")}
    </Button>
  );
}

// 이렇게 쓴다 - 여러 곳이 쓰는 요청이라 자원 hook(hooks/use-publish-post.ts)에 utils 가 만든 본문을 넘긴다
export function PublishPostButton({ postId }: { postId: string }): JSX.Element {
  const publishing: PublishPost = usePublishPost();
  ...
  function publish(): void {
    const payload: PublishPostPayload = buildPublishPayload(postId);
    publishing.publish(payload);
  }

  return (
    <Button type="button" disabled={publishing.isPublishing} onClick={publish}>
      {t("posts.publish")}
    </Button>
  );
}
```

```tsx
// 피할 형태 - 누르는 것을 div 로 그렸고, 아이콘만 있는데 이름이 없다
<div onClick={publish}>
  <PublishIcon />
</div>

// 이렇게 쓴다 - Button 으로 그리고 aria-label 로 이름을 붙인다
<Button type="button" aria-label={t("posts.publish")} onClick={publish}>
  <PublishIcon aria-hidden="true" />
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

| 상황                           | 이렇게 한다                                   | 이렇게 하지 않는다                           |
|--------------------------------|-----------------------------------------------|----------------------------------------------|
| 버튼을 누르면 요청을 보낸다    | `useMutation` 을 거친다                       | `onClick` 안에서 fetcher 를 직접 부른다      |
| 같은 요청을 여러 곳이 쓴다     | 자원 hook 에 모은다                           | 쓰는 곳마다 `useMutation` 을 다시 쓴다       |
| 요청 본문을 만들어야 한다      | `utils/` 함수가 만들고 핸들러는 넘기기만 한다 | 컴포넌트 안에서 본문을 조립한다              |
| 버튼 하나만 그 요청을 쓴다     | 버튼 안에서 `useMutation` 을 불러도 된다      | 그 요청만을 위해 hook 파일을 미리 만든다     |
| 쓸 자원 hook 이 이미 있다      | 버튼에서 바로 부른다                          | 자원 hook 을 감싸는 버튼 전용 hook 을 만든다 |
| 요청이 진행 중이다             | hook 이 준 진행 값으로 `disabled`             | 진행 중에도 다시 누를 수 있다                |
| 라이브러리가 클래스를 요구한다 | 맨 `<button>` 을 쓴다                         | 다른 버튼까지 맨 `<button>` 으로 그린다      |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                       | 어긋나는 규칙                         |
|------------------------------------------------------------|---------------------------------------|
| `onClick` 안에서 fetcher 를 부르거나 요청 본문을 계산한다  | 요청은 `useMutation`, 계산은 `utils/` |
| 자원 hook 하나를 부르고 결과만 돌려주는 버튼 전용 hook     | 자원 hook 을 버튼에서 바로 부른다     |
| `onClick` 이 붙은 `<div>` 나 `<tr>`, 이름 없는 아이콘 버튼 | 누르는 것은 이름 있는 `Button` 이다   |
| 요청 중에도 막히지 않는 버튼                               | 요청 중에는 `disabled`                |
| TSX 에 `style` 속성, 이어 쓴 클래스 문자열, `cn()` 이 있다 | 스타일은 CSS 모듈 파일에 둔다         |
