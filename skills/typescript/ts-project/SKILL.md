---
name: ts-project
description: >-
  TypeScript 프로젝트를 관리하는 규칙 - 컴파일러가 하는 일과 안 하는 일, tsconfig 의 strict 옵션, 타입 오류를
  끄지 않고 고치기, 타입 파일을 두는 위치, 외부 모듈과 전역 값의 타입 선언(.d.ts), 타입 전용 import, 객체와
  함수 중 무엇으로 묶을지. tsconfig 를 건드리거나, 타입 오류를 해결하거나, 타입/enum 파일의 위치를 정하거나,
  타입 없는 라이브러리를 쓸 때 사용한다. 개별 타입을 적는 규칙은 ts-types 가 맡는다.
---

# 프로젝트 관리: 컴파일, 타입 파일, 구조

타입 검사를 돌리고 타입 파일을 관리하는 규칙이다. 「우아한 타입스크립트 with 리액트」 6장, 12장, 13장의 주제를
다룬다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **code-conventions 가 앞선다.** 이 스킬과 **code-conventions** 스킬이 어긋나면 **code-conventions** 를 따른다.

## 한눈에 보기

| 하려는 일                 | 방법                                              |
|---------------------------|---------------------------------------------------|
| 타입 검사                 | `npm run typecheck` (`tsc --noEmit`)              |
| 타입 오류가 났다          | 원인을 고친다. 주석이나 `as` 로 끄지 않는다       |
| 타입만 가져온다           | `import type`                                     |
| 도메인 안에서만 쓰는 타입 | `src/<도메인>/types`, `src/<도메인>/enums`        |
| 여러 도메인이 쓰는 타입   | `src/common/types`, `src/common/enums`            |
| 타입 없는 라이브러리      | `@types/...` 를 먼저 찾고, 없으면 `.d.ts` 로 선언 |

## 컴파일러가 하는 일과 안 하는 일

- 타입 검사와 코드 변환은 따로 돈다. 이 프로젝트에서 변환은 Babel 이 하고, `tsc` 는 검사만 한다
  (`tsc --noEmit`).
- **타입 오류가 있어도 앱은 빌드되고 실행된다.** 넘기기 전에 `npm run typecheck` 를 직접 돌린다.
- **타입은 실행 중에 없다.** 서버 응답, 저장된 값, WebView 메시지처럼 밖에서 온 값은 타입을 적었다고 검증되지
  않는다. 실행 중 검사는 타입 가드로 따로 한다(`ts-narrowing`).
- Babel 은 파일을 하나씩 변환한다. 다른 파일의 정보가 필요한 문법(`const enum`, `namespace`)은 쓰지 않는다.

## tsconfig

- `strict`, `noUnusedLocals`, `noUnusedParameters` 가 켜져 있다. 오류를 없애려고 이 옵션을 끄거나 약하게 바꾸지
  않는다. `tsconfig.json` 변경은 사용자에게 먼저 묻는다.
- `strict` 는 `null`/`undefined` 검사(`strictNullChecks`)와 암묵적 `any` 금지(`noImplicitAny`)를 포함한다.
  두 옵션이 잡는 오류는 실제 버그일 가능성이 높다.

## 타입 오류를 끄지 않는다

오류가 나면 아래 순서로 본다.

1. **코드가 틀렸는가.** 대부분 여기다. 빠진 분기, 빠진 필드, 잘못된 인자를 고친다.
2. **타입이 틀렸는가.** 실제 값과 다르게 적은 타입을 고친다.
3. **컴파일러가 알 수 없는 사실인가.** 타입 가드로 알려 준다. 그래도 안 될 때만 `as` 를 쓰고, 이유가 한 줄로
   설명되어야 한다.

- `@ts-ignore` 와 `any` 로 오류를 덮지 않는다.
- 꼭 꺼야 한다면 `@ts-expect-error` 를 쓴다. 오류가 사라지면 그 줄이 오류가 되어, 필요 없어진 것을 알 수 있다.
- 쓰지 않는 매개변수는 지운다. 자리를 지켜야 하면 이름 앞에 `_` 를 붙인다.

## 타입 파일의 위치

- 타입은 쓰는 곳 가까이에 둔다. 한 파일에서만 쓰면 그 파일에, 한 도메인에서만 쓰면 `src/<도메인>/types` 에 둔다.
- 두 도메인 이상이 쓰게 되었을 때 `src/common/types` 로 올린다. 미리 올려 두지 않는다.
- enum 은 `enums`, 그 밖의 타입은 `types` 에 둔다.
- 서버와 주고받는 모양(DTO)과 앱이 쓰는 모양은 파일을 나눈다(`ts-api`).
- 타입만 가져올 때는 `import type` 을 쓴다. 변환 뒤에 import 가 남지 않고, 순환 참조가 실행 중 문제로 번지지
  않는다. enum 은 실행 중에도 있는 값이므로, 멤버를 값으로 쓰면 일반 `import` 로 가져온다.

```ts
import { StartupState } from "../enums/startup";
import type { StartupResult } from "../types/startup";
```

## 선언 파일(.d.ts)

- 라이브러리에 타입이 없으면 `@types/<이름>` 을 먼저 찾는다. 새 의존성 추가는 사용자에게 먼저 묻는다.
- 그래도 없으면 `declare module "<이름>"` 으로 **쓰는 부분만** 선언한다. 모듈 전체를 `any` 로 선언하지 않는다.
- 이미 있는 타입에 필드를 더할 때는 같은 이름의 `interface` 를 다시 선언해 합친다. 원본 타입 파일을 고치지
  않는다.
- 전역에 값을 더하지 않는다. 필요한 값은 모듈에서 내보내고 가져온다.

```ts
declare module "legacy-geo" {
  export function distanceMeters(from: LatLng, to: LatLng): number;
}
```

## 객체로 묶을지 함수로 둘지

- 기본은 **함수와 평범한 객체**다. 판단과 계산은 `services` 의 순수 함수로 쓴다.
- 클래스는 필요한 곳에만 쓴다. 이 프로젝트에서는 `instanceof` 로 가를 오류(`Error` 하위 클래스)가 그 경우다.
- 구현이 하나뿐인 인터페이스, 한 번만 쓰는 상속 구조를 만들지 않는다. 두 번째 구현이 생길 때 뽑는다.
- 층마다 맡은 일이 하나다. 의존 방향은 `screens -> hooks -> services -> api -> lib` 한쪽으로만 흐르고,
  아래층이 위층을 가져오지 않는다. (**code-conventions** 규칙)
