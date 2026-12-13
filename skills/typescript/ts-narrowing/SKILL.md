---
name: ts-narrowing
description: >-
  넓은 타입을 분기 안에서 좁히는 규칙 - typeof/instanceof/in 타입 가드, is 로 만드는 사용자 정의 타입 가드,
  판별 필드로 가르는 유니온, 빠진 경우를 컴파일 오류로 잡는 never 검사. unknown 이나 유니온 값을 다룰 때,
  상태나 종류에 따라 분기하는 코드를 쓰거나 고칠 때 사용한다. 타입을 선언하는 규칙은 ts-types 가 맡는다.
---

# 타입 좁히기: 분기 안에서 타입을 확정한다

여러 타입일 수 있는 값을 분기에서 하나로 확정하는 규칙이다. 「우아한 타입스크립트 with 리액트」 4장의 주제를
다룬다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.
> 적용한 저장소에 **code-conventions** 스킬이 있으면, 저장소 문서에 없는 관례는 그 스킬을 따른다.

## 한눈에 보기

| 좁히려는 것                   | 방법                        |
|-------------------------------|-----------------------------|
| 원시 타입(`string`, `number`) | `typeof`                    |
| 클래스의 인스턴스(오류 등)    | `instanceof`                |
| 속성이 있는 객체인지          | `in`                        |
| 같은 검사를 여러 곳에서 쓴다  | `is` 를 반환하는 함수       |
| 종류가 여러 개인 객체         | 판별 필드(`status`, `type`) |
| 모든 경우를 다뤘는지          | `never` 검사                |

## 단언하지 말고 좁힌다

- `as` 로 타입을 바꾸면 실제 값이 달라도 컴파일러가 모른다. 조건문으로 좁히면 컴파일러가 분기 안의 타입을
  확정해 준다.
- 좁힌 결과를 변수에 담을 때는 `const` 에 담는다. `let` 이나 객체 속성은 중간에 바뀔 수 있어서 좁힌 결과가
  풀린다.

## 기본 타입 가드

- **`typeof`**: 원시 타입을 가른다. `typeof null` 은 `"object"` 이므로 객체 검사에는 `value !== null` 을 함께 쓴다.
- **`instanceof`**: 클래스로 만든 값을 가른다. 오류 종류를 가를 때 쓴다.
- **`in`**: 어떤 속성이 있는 객체인지 가른다.

```ts
function describe(error: unknown): string {
  if (error instanceof ApiError) {
    return `서버 오류 (${error.status})`;
  }
  if (typeof error === "string") {
    return error;
  }
  return "알 수 없는 오류";
}
```

## 사용자 정의 타입 가드

- 같은 검사를 여러 곳에서 쓰면 `value is T` 를 반환하는 함수로 뺀다.
- 이 함수는 컴파일러가 검증하지 않는다. 함수 안의 검사가 틀리면 틀린 타입이 그대로 퍼진다. 검사를 실제로
  충분히 하고, 테스트를 하나 남긴다.
- 배열에서 빈 값을 걸러 낼 때 `filter` 에 타입 가드를 넘기면 결과 타입도 좁혀진다.

```ts
function isLatLng(value: unknown): value is LatLng {
  return typeof value === "object" && value !== null && "lat" in value && "lng" in value;
}
```

## 판별 필드로 가르는 유니온

- 종류에 따라 모양이 다른 값은, 모든 종류가 공통으로 갖는 판별 필드 하나로 가른다.
- 판별 필드의 값은 enum 멤버나 리터럴처럼 **하나의 값으로 고정된 타입**이어야 한다. `string`, `number` 같은
  넓은 타입은 판별 필드가 될 수 없다.
- "있을 수도 없을 수도 있는 필드 여러 개"로 상태를 표현하지 않는다. 불가능한 조합(성공인데 데이터가 없음)이
  타입으로 허용된다.

```ts
export type AppInfoResult =
  | { status: AppInfoStatus.SUCCESS; serverVersion: string; ipCountryCode: string }
  | { status: AppInfoStatus.LOADING }
  | { status: AppInfoStatus.FAILED };

if (appInfo.status === AppInfoStatus.SUCCESS) {
  appInfo.ipCountryCode;
}
```

## 빠진 경우를 컴파일 오류로 잡는다

- enum 이나 유니온의 모든 경우를 다뤄야 하는 분기는 마지막에 `never` 검사를 둔다. 나중에 종류가 늘면 이
  자리에서 컴파일 오류가 나서, 고칠 곳을 놓치지 않는다.
- 모든 경우에 값이 하나씩 대응하면 분기 대신 `Record<enum, 값>` 을 쓴다. 키를 빠뜨리면 같은 효과로 오류가
  난다.

```ts
function messageOf(status: AppInfoStatus): string {
  switch (status) {
    case AppInfoStatus.LOADING:
      return "서버에 연결하고 있어요";
    case AppInfoStatus.FAILED:
      return "서버에 연결할 수 없어요";
    case AppInfoStatus.SUCCESS:
      return "";
    default: {
      const missed: never = status;
      return missed;
    }
  }
}
```

## 좁힌 결과가 풀리는 경우

- 좁힌 뒤 `await` 나 콜백 안으로 들어가면 `let` 변수와 객체 속성은 다시 넓어진다. 좁힌 값을 `const` 로 꺼내
  둔다.
- 조건을 `boolean` 변수에 담아도 `const` 이고 원본이 `const` 이면 좁히기가 유지된다. 여러 조건을 `&&` 로
  합친 변수에서는 풀릴 수 있으므로, 그때는 분기를 나눠 쓴다.
