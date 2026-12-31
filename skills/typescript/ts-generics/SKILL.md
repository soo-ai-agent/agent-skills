---
name: ts-generics
description: >-
  제네릭과 타입 연산을 쓰는 규칙 - 제네릭이 필요한 때와 아닌 때, extends 제약, 내장 유틸리티 타입, 매핑 타입,
  템플릿 리터럴 타입, 조건부 타입과 infer. 제네릭 함수/훅/컴포넌트를 만들거나, 기존 타입에서 새 타입을 계산해
  만들 때 사용한다. 기본 타입 선언은 ts-types, 분기에서 좁히는 일은 ts-narrowing 이 맡는다.
---

# 제네릭과 타입 연산: 타입을 재사용한다

타입을 매개변수로 받거나, 기존 타입에서 새 타입을 계산하는 규칙이다. 「우아한 타입스크립트 with 리액트」 3장,
5장의 주제를 다룬다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.
> 적용한 저장소에 **code-conventions** 스킬이 있으면, 저장소 문서에 없는 관례는 그 스킬을 따른다.

## 먼저 필요한지 묻는다

타입 연산은 읽기 어렵다. 아래 순서로 내려가며, 앞 단계로 되면 거기서 멈춘다.

1. 구체적인 타입 하나로 충분한가. 그러면 제네릭을 쓰지 않는다.
2. 내장 유틸리티 타입(`Pick`, `Omit`, `Partial`, `Record`)으로 되는가.
3. 제네릭 하나로 되는가.
4. 그래도 안 될 때만 조건부 타입과 `infer` 를 쓴다.

## 제네릭을 쓰는 때

- **입력 타입과 출력 타입이 이어져 있을 때** 쓴다. 넣은 타입이 그대로, 또는 변형되어 나오는 함수다.
- 타입 매개변수가 한 번만 나오면 제네릭이 필요 없다. 그 자리에 구체적인 타입이나 `unknown` 을 쓴다.
- `any` 대신 쓰는 것이 제네릭이다. `any` 는 타입을 잃고, 제네릭은 타입을 전달한다.

```ts
function pickEvenly<Item>(items: Item[], count: number): Item[] {
  const step = items.length / count;
  return Array.from({ length: count }, (_: unknown, index: number): Item => items[Math.floor(index * step)]);
}
```

## 제네릭 작성 규칙

- 이름은 `T` 한 글자보다 뜻이 드러나는 이름(`Item`, `Response`)을 쓴다. 매개변수가 하나뿐인 짧은 함수는 `T` 도
  괜찮다.
- 받을 수 있는 타입을 `extends` 로 제한한다. 함수 안에서 쓰는 속성이 있다는 것을 컴파일러가 알게 된다.
- 호출하는 쪽에서 타입 인자를 적지 않아도 추론되게 만든다. 매번 `<...>` 를 적어야 하면 설계를 다시 본다.
- `.tsx` 파일의 화살표 함수 제네릭은 JSX 태그로 읽힐 수 있다. `function` 선언으로 쓴다.

```ts
function sortByName<Item extends { name: string }>(items: Item[]): Item[] {
  return [...items].sort((a: Item, b: Item): number => a.name.localeCompare(b.name));
}
```

## 내장 유틸리티 타입

같은 필드를 다시 적지 말고 기존 타입에서 만든다. 원본이 바뀌면 함께 바뀐다.

| 유틸리티         | 만드는 타입                      |
|------------------|----------------------------------|
| `Pick<T, K>`     | 일부 필드만 고른 타입            |
| `Omit<T, K>`     | 일부 필드를 뺀 타입              |
| `Partial<T>`     | 모든 필드가 선택인 타입          |
| `Required<T>`    | 모든 필드가 필수인 타입          |
| `Readonly<T>`    | 모든 필드가 읽기 전용인 타입     |
| `Record<K, V>`   | 키 `K` 마다 값 `V` 를 갖는 타입  |
| `NonNullable<T>` | `null` 과 `undefined` 를 뺀 타입 |
| `ReturnType<F>`  | 함수 `F` 의 반환 타입            |
| `Parameters<F>`  | 함수 `F` 의 매개변수 튜플        |
| `Awaited<P>`     | `Promise` 가 풀린 뒤의 타입      |

```ts
type SavedPlaceDraft = Omit<SavedPlace, "id">;
type AppInfo = Awaited<ReturnType<typeof getAppInfo>>;
```

## 인덱스 접근과 매핑 타입

- **인덱스 접근**: 다른 타입의 필드 타입이 필요하면 `T["field"]` 로 꺼낸다. 같은 타입을 다시 적지 않는다.
- **매핑 타입**: 키마다 같은 규칙으로 값을 바꾼 타입이 필요하면 `{ [K in keyof T]: ... }` 를 쓴다. 내장
  유틸리티로 되면 직접 쓰지 않는다.

```ts
type Coordinates = RouteOption["path"][number];
type Flags<T> = { [K in keyof T]: boolean };
```

## 템플릿 리터럴 타입

- 문자열의 **형태**가 정해져 있을 때 쓴다(`${number}px`, `on${Capitalize<Name>}`).
- 유니온끼리 조합하면 경우의 수가 곱해진다. 조합이 수십 개를 넘으면 컴파일이 느려지고 오류 메시지를 읽을 수
  없으므로 `string` 으로 둔다.

## 조건부 타입과 infer

- `T extends U ? X : Y` 는 타입에 쓰는 `if` 다. 입력 타입에 따라 출력 타입이 갈릴 때만 쓴다.
- `infer` 는 타입의 일부를 꺼내 이름을 붙인다. 내장 유틸리티(`ReturnType`, `Awaited`, `Parameters`)가 이미 하는
  일은 직접 만들지 않는다.
- 유니온을 넣으면 멤버마다 따로 계산된다. 통째로 비교하려면 `[T] extends [U]` 로 감싼다.
- 조건부 타입이 두 겹을 넘으면 읽을 수 없다. 함수 오버로드나 타입 두 개로 나누는 방법을 먼저 본다.

```ts
type ElementOf<List> = List extends readonly (infer Element)[] ? Element : never;
```

## 직접 만든 유틸리티 타입

- 프로젝트에 같은 타입 연산이 두 번 이상 나올 때만 이름을 붙여 뺀다.
- 한 줄 설명 없이 이름만으로 뜻이 읽히지 않으면 쓰지 않는다. 읽는 사람이 타입 퍼즐을 풀게 하지 않는다.
