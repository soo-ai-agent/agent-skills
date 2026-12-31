---
name: ts-types
description: >-
  TypeScript 타입을 선언하고 고르는 규칙 - any 대신 unknown, type 과 interface 구분, enum, 배열과 튜플,
  객체 키를 좁히는 Record, as const 로 값에서 타입 만들기. 타입/인터페이스/enum 을 새로 만들거나 고칠 때,
  any 나 타입 단언을 쓰려 할 때 사용한다. 분기에서 타입을 좁히는 일은 ts-narrowing, 제네릭과 타입 연산은
  ts-generics 가 맡는다.
---

# 타입 선언: 어떤 타입을 고를 것인가

값의 모양을 타입으로 적을 때 지키는 규칙이다. 「우아한 타입스크립트 with 리액트」 2장, 3장, 5장의 주제를
다룬다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.
> 적용한 저장소에 **code-conventions** 스킬이 있으면, 저장소 문서에 없는 관례는 그 스킬을 따른다.

## 한눈에 보기

| 상황                          | 고를 것                         |
|-------------------------------|---------------------------------|
| 모양을 모르는 값을 받는다     | `unknown` 으로 받고 좁혀서 쓴다 |
| 허용 값이 정해진 집합이다     | enum                            |
| 객체의 모양을 적는다          | `interface`                     |
| 유니온, 튜플, 함수 타입이다   | `type`                          |
| 길이와 자리가 정해진 배열이다 | 튜플                            |
| 키가 정해진 객체다            | `Record<키 enum, 값>`           |
| 상수 객체에서 타입을 얻는다   | `as const` 와 `typeof`          |

## any 를 쓰지 않는다

- `any` 는 타입 검사를 끈다. 한 번 쓰면 그 값을 받는 모든 코드로 퍼진다.
- 모양을 모르는 값(`catch` 의 오류, `JSON.parse` 결과, 저장소에서 읽은 값)은 `unknown` 으로 받는다.
  `unknown` 은 좁히기 전에는 쓸 수 없어서 검사를 강제한다. 좁히는 방법은 **ts-narrowing** 을 따른다.
- 타입 오류를 없애려고 `as any`, `@ts-ignore`, `@ts-expect-error` 를 넣지 않는다. 타입이 틀렸다는 신호이므로
  타입을 고친다.

```ts
try {
  await saveGuardian(guardian);
} catch (error: unknown) {
  if (error instanceof ApiError) {
    notify.info(error.message);
  }
}
```

## 타입 단언(as)은 마지막 수단이다

- `as` 는 "내가 컴파일러보다 잘 안다"는 선언이다. 틀려도 컴파일러가 잡지 못한다.
- 먼저 타입 가드로 좁히거나, 선언하는 쪽의 타입을 정확하게 고친다.
- 써야 한다면 값이 만들어지는 경계(외부 라이브러리 반환값 등) 한 곳에만 쓴다. `as unknown as T` 처럼 두 번
  거치는 단언은 쓰지 않는다.
- `as const` 는 단언이 아니라 "값을 넓히지 말라"는 표시라서 자유롭게 쓴다.

## type 과 interface

- 객체의 모양(props, DTO, 모델)은 `interface` 로 적는다. 오류 메시지에 이름이 그대로 나오고 `extends` 로
  확장하기 쉽다.
- 유니온, 교차, 튜플, 함수 타입, 다른 타입에서 계산한 타입은 `type` 으로 적는다. `interface` 로는 쓸 수 없다.
- 같은 이름의 `interface` 를 두 번 선언하면 합쳐진다. 의도하지 않은 병합을 피하려고 이름을 겹치지 않는다.

## enum

- 상태, 종류, 구분 코드처럼 허용 값이 정해진 집합은 enum 으로 선언한다.
- 멤버는 `UPPER_SNAKE_CASE` 로 쓰고, 값은 문자열로 명시한다. 숫자 enum 은 범위 밖 숫자도 대입되므로 쓰지
  않는다.
- 비교와 대입은 문자열이 아니라 enum 멤버로 한다.
- `const enum` 은 쓰지 않는다. Babel(Expo)이 파일 단위로 변환하기 때문에 다른 파일의 `const enum` 값을 넣어 줄
  수 없다.

```ts
export enum GpsRegion {
  CHECKING = "CHECKING",
  KOREA = "KOREA",
  OUTSIDE_KOREA = "OUTSIDE_KOREA",
}
```

## 없음을 표현하는 타입

| 타입        | 뜻                          | 쓰는 곳                                                        |
|-------------|-----------------------------|----------------------------------------------------------------|
| `void`      | 반환값을 쓰지 않는다        | 반환값이 없는 함수의 반환 타입                                 |
| `never`     | 그런 값은 있을 수 없다      | 항상 던지는 함수, 모든 경우를 다룬 뒤의 값                     |
| `undefined` | 값이 아직 없다              | 선택 속성(`name?: string`)                                     |
| `null`      | 값이 없음을 일부러 표시했다 | 찾지 못함(`find()` 결과의 `?? null`), 외부 API 가 그렇게 줄 때 |

- `null` 과 `undefined` 를 같은 뜻으로 섞어 쓰지 않는다. 선택 필드는 API 경계에서 빈 문자열, 빈 배열, 0 으로
  정규화한다.
- "아직 모름"은 `null` 대신 상태 enum(`CHECKING` 등)으로 나타낸다.

## 배열과 튜플

- 같은 타입이 여러 개면 `T[]` 로 적는다. `Array<T>` 와 섞어 쓰지 않는다.
- 자리마다 뜻이 다르면 튜플로 적는다. 자리에 이름을 붙이면 읽기 쉽다.
- 바꾸지 않을 배열 매개변수는 `readonly T[]` 로 받는다.

```ts
type LatLngPair = [lat: number, lng: number];
```

## 객체의 키를 좁힌다

- `Record<string, T>` 나 `{ [key: string]: T }` 는 없는 키를 읽어도 `T` 라고 답한다. 실제로는 `undefined` 다.
- 키가 정해져 있으면 enum 이나 유니온을 키로 쓴다. 키를 빠뜨리면 컴파일 오류가 난다.
- 일부 키만 있을 수 있으면 `Partial<Record<키, T>>` 로 적어 "없을 수 있음"을 타입에 드러낸다.

```ts
const MARKER_COLORS: Record<MapMarkerType, string> = {
  [MapMarkerType.ORIGIN]: colors.primary,
  [MapMarkerType.DESTINATION]: colors.amber,
};
```

## 값에서 타입을 얻는다

- 상수 객체나 배열이 먼저 있고 타입이 그것을 따라가야 하면, 타입을 따로 적지 말고 값에서 뽑는다.
- `as const` 로 값을 고정하고 `typeof` 와 `keyof` 로 타입을 만든다. 값과 타입이 어긋날 수 없다.

```ts
export const colors = { bg: "#0f172a", text: "#f8fafc" } as const;
type ColorName = keyof typeof colors;
```

## 자료형 선언은 필수다

- 변수, 상수, 구조 분해, 함수의 매개변수와 반환 타입을 모두 적는다. 추론에 맡기지 않는다.
  (`eslint` 의 `typedef`/`explicit-function-return-type` 으로 검사한다)
- 리터럴 타입이 아니라 일반 타입을 적는다(`3000` 이 아니라 `number`). enum 멤버는 그 enum 타입을 적는다.
- 콜백의 매개변수와 반환값에도 적는다(`items.map((item: Item): string => item.name)`). **code-conventions** 나 계층
  스킬이 다르게 정하면 그것을 따른다.
- 예외는 `StyleSheet.create` 로 만드는 `*.styles.ts` 의 `styles` 하나다.

```ts
const SPLASH_MINIMUM_MS: number = 3_000;
const isReady: boolean = isAppInfoLoaded && isUpdateCleared;
const { steps, path }: RouteOption = routeOption;
const [places, setPlaces] = useState<SavedPlace[]>([]);
```
