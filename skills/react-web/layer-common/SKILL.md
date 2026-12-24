---
name: layer-common
description: >-
  화면 계층 스킬 모두에 똑같이 적용되는 작성 규칙.
  `src/` 의 파일을 쓰거나 고치거나 리뷰할 때 그 파일의 계층 스킬과 함께 사용한다.
  "매개변수 줄바꿈", "import 줄바꿈", "함수 선언 모양", "모든 계층 공통" 요청에도 사용한다.
applies-to: [react-web]
---

# 계층 공통

app, features, 공용 코드 어느 파일에나 똑같이 적용되는 규칙이다.
한 계층에만 해당하는 규칙은 그 계층의 스킬에 둔다.

## 한눈에

- 맡는 파일: `src/` 의 모든 `.ts`, `.tsx`
- 꼭 지킬 것:
  - 함수의 매개변수는 `function` 과 같은 줄에 한 줄로 적는다.
  - import 문은 하나를 한 줄로 적는다.
  - 변수, 매개변수, 반환값에 자료형을 적는다. 추론되는 값도 적는다.
  - 이미 이름이 있는 값을 다른 변수에 옮겨 담지 않는다.

## 함수 매개변수

함수의 매개변수는 `function` 과 같은 줄에 한 줄로 적는다.
컴포넌트의 props 구조 분해도 같다.
줄이 길어져도 한 줄에 하나씩 풀지 않는다.

```tsx
export function PostListItem({post, isSelected, onSelect}: {
  post: Post;
  isSelected: boolean;
  onSelect: (postId: string) => void;
}): JSX.Element {
```

```ts
export async function savePost(postId: string, title: string): Promise<void> {
```

```ts
// 피할 형태: 매개변수를 한 줄에 하나씩 풀었다
export async function savePost(
  postId: string,
  title: string,
): Promise<void> {
```

## import 문

import 문은 하나를 한 줄로 적는다.
가져오는 이름이 많아 줄이 길어져도 한 줄에 하나씩 풀지 않는다.

```ts
import { usePostFilter, type PostFilter } from "@/features/posts/hooks/use-post-filter";
```

```ts
// 피할 형태: 가져오는 이름을 한 줄에 하나씩 풀었다
import {
  usePostFilter,
  type PostFilter,
} from "@/features/posts/hooks/use-post-filter";
```

한 줄이 200자를 넘으면 프로젝트의 eslint 줄 길이 규칙이 막는다.
그때만 값 import 와 `import type` 두 줄로 나눈다.

```ts
import { usePostFilter } from "@/features/posts/hooks/use-post-filter";
import type { PostFilter } from "@/features/posts/hooks/use-post-filter";
```

## 자료형 명시

변수, 매개변수, 함수의 반환값에 자료형을 적는다.
추론되는 값도 적는다.
`map`, `filter` 같은 함수나 `onClick` 같은 props 에 넘기는 콜백도 매개변수와 반환값에 자료형을 적는다.

```ts
const title: string = post.title.trim();
const openPosts: Post[] = posts.filter((post: Post): boolean => post.isOpen);

function countOpenPosts(posts: Post[]): number {
  return posts.filter((post: Post): boolean => post.isOpen).length;
}
```

```ts
// 피할 형태: 자료형을 알려면 오른쪽 식과 부르는 함수를 따라가야 한다
const title = post.title.trim();
const openPosts = posts.filter((post) => post.isOpen);

function countOpenPosts(posts: Post[]) {
  return posts.filter((post) => post.isOpen).length;
}
```

- `useState` 는 변수 대신 `useState<boolean>(false)` 처럼 호출에 자료형을 적는다.
- 자료형에는 이름 붙인 타입을 적는다. `{ id: string; name: string }` 같은 모양을 그 자리에 풀어 적지 않는다.
  이름이 없으면 그 모양을 받는 쪽(props, 매개변수)의 타입에 이름을 붙여 내보내고 그 이름을 적는다.
- `find()` 처럼 찾지 못하면 값을 돌려주지 않는 함수의 결과에는 `?? null` 을 붙이고 `Post | null` 로 적는다.
  자료형을 적기 어렵다는 이유로 비워 두지 않는다.
- `for...of` 의 반복 변수는 문법상 자료형을 적을 수 없다. 이 자리만 비워 둔다.
- 조건을 담은 `const` 에도 `boolean` 을 적는다. 다른 값의 타입을 좁혀야 하는 자리에서는 그 `const` 대신 조건식을
  직접 쓴다. `boolean` 을 적은 `const` 로는 TypeScript 가 타입을 좁히지 못한다.

```ts
const isNode: boolean = kind === ItemKind.Node;
// kind 를 좁혀야 하는 자리: isNode 대신 조건식을 쓴다
const scope: ScopeKey = kind === ItemKind.Node ? `node:${id}` : `asset:${kind}:${id}`;
```

## 값 옮겨 담기

이미 이름이 있는 값을 다른 변수에 그대로 옮겨 담지 않는다.
`tree.data` 를 `data` 에 담으면 같은 값의 이름이 둘이 되고, 읽는 사람은 `data` 가 어디서 왔는지 다시 찾아야 한다.

```tsx
if (tree.status !== InfrastructureLoadStatus.Success) {
  return <></>;
}
const rackCount: number = tree.data.racks.length;
```

```tsx
// 피할 형태: data 는 tree.data 와 같은 값이다
const data: InfrastructureSnapshotVO = tree.data;
const rackCount: number = data.racks.length;
```

- 객체에 넣을 때는 `{ data: tree.data }` 처럼 키와 값을 함께 적는다.
- 계산하거나 조건으로 고른 값은 변수에 담는다. 옮겨 담기가 아니다.

## 적발 신호

| 신호                                                        | 고치는 법           |
|-------------------------------------------------------------|---------------------|
| 매개변수나 props 구조 분해를 한 줄에 하나씩 풀어 적었다     | 한 줄로 합친다      |
| import 문의 이름을 한 줄에 하나씩 풀어 적었다               | 한 줄로 합친다      |
| 변수, 매개변수, 반환값에 자료형이 없다                      | 자료형을 적는다     |
| `const data = tree.data` 처럼 값을 그대로 옮겨 담았다       | 원래 이름을 쓴다    |
