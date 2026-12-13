---
name: ts-api
description: >-
  서버 통신 코드의 타입 규칙 - api/services/hooks 로 역할 나누기, 응답 DTO 와 화면용 타입 구분, API 경계에서
  빈 값 정규화, Error 하위 클래스와 instanceof 로 오류 가르기, 인터셉터, react-query 훅의 타입, 테스트에서
  API 를 대신하는 법. 서버 요청/응답/오류 처리 코드를 쓰거나 고칠 때 사용한다. 화면과 컴포넌트의 타입은
  ts-react 가 맡는다.
---

# 서버 통신: 요청, 응답, 오류의 타입

서버와 주고받는 값을 타입으로 다루는 규칙이다. 「우아한 타입스크립트 with 리액트」 7장의 주제를 다룬다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **code-conventions 가 앞선다.** 이 스킬과 **code-conventions** 스킬이 어긋나면 **code-conventions** 를 따른다.

## 한눈에 보기

| 층         | 하는 일                                         | 다루는 타입            |
|------------|-------------------------------------------------|------------------------|
| `api`      | 경로와 메서드로 요청하고 응답을 그대로 돌려준다 | 요청/응답 DTO          |
| `services` | 응답을 앱이 쓰는 모양으로 바꾸고 판단한다       | 화면용 타입, 상태 enum |
| `hooks`    | 언제 부를지 정하고 결과를 상태로 들고 있는다    | 화면용 타입            |
| `screens`  | 받은 값을 그린다                                | 화면용 타입            |

## 요청은 api 층에서만 한다

- 화면과 훅에서 `axios` 를 직접 부르지 않는다. 도메인의 `api` 파일에 함수로 둔다.
- 요청은 `src/common/api/httpClient.ts` 의 `api.get`/`api.post`/`api.put`/`api.delete` 로만 보낸다. 응답 본문만
  돌려주고, HTTP 오류는 `ApiError` 로 던진다.
- 공통 설정(기본 주소, 제한 시간, 공통 헤더)은 `src/common/api/httpClient.ts` 한 곳에 있다. 요청마다 다시 적지
  않는다.
- 경로는 상수로 빼지 않고 `api.get("/api/app-info")` 처럼 호출하는 자리에 문자열로 적는다.
- 요청 함수의 반환 타입은 `Promise<응답 타입>` 으로 적고, `api.get<응답 타입>(...)` 처럼 제네릭으로 응답
  타입을 넘긴다. 응답을 `as` 로 단언하지 않는다.

```ts
export function requestAppInfo(): Promise<ServerInfo> {
  return api.get<ServerInfo>("/api/app-info");
}
```

## 응답 타입은 서버가 주는 모양 그대로 적는다

- 응답 DTO 는 서버 계약을 옮긴 타입이다. 화면에 편한 모양으로 미리 바꿔 적지 않는다.
- 서버가 빠뜨릴 수 있는 필드는 선택 필드(`?`)로 적는다. 항상 온다고 믿고 필수로 적으면, 빠졌을 때 타입은
  통과하고 실행 중에 깨진다.
- 제네릭으로 넘긴 응답 타입은 **검증이 아니라 약속**이다. 실제 응답이 달라도 컴파일러는 모른다. 믿을 수 없는
  값은 `unknown` 으로 받아 타입 가드로 확인한다(`ts-narrowing`).

## 화면용 타입으로 바꾸는 곳은 services 다

- 응답 DTO 를 화면까지 그대로 내려보내지 않는다. `services` 에서 앱이 쓰는 타입으로 한 번 바꾼다. 서버 필드가
  바뀌어도 고칠 곳이 한 곳이다.
- 선택 필드는 이 자리에서 빈 문자열, 빈 배열, `0` 으로 정규화한다. 안쪽 코드에 `null`/`undefined` 검사가 퍼지지
  않는다. (**code-conventions** 규칙)
- 성공/실패/대기는 판별 필드가 있는 유니온으로 돌려준다. 실패를 `null` 이나 빈 객체로 표현하지 않는다.

```ts
export async function getAppInfo(): Promise<AppInfoResult> {
  try {
    const data = await requestAppInfo();
    return {
      status: AppInfoStatus.SUCCESS,
      serverVersion: data.serverVersion ?? "",
      updateRequirement: judgeUpdateRequirement(data),
      ipCountryCode: data.ipCountryCode ?? "",
    };
  } catch {
    return { status: AppInfoStatus.FAILED };
  }
}
```

## 오류는 클래스로 가른다

- `catch` 로 잡은 값의 타입은 `unknown` 이다. `as` 로 단언하지 말고 `instanceof` 로 좁힌다.
- 호출하는 쪽이 구분해서 처리해야 하는 실패는 `Error` 하위 클래스로 만든다. 메시지 문자열을 비교해서 가르지
  않는다.
- 하위 클래스는 `name` 을 정하고, 필요한 값(상태 코드 등)을 `readonly` 필드로 갖는다.
- HTTP 오류를 `ApiError` 로 바꾸는 일은 응답 인터셉터가 이미 한다. 요청마다 다시 바꾸지 않는다.
- 응답이 없는 실패(네트워크 끊김, 제한 시간 초과)는 `ApiError` 가 아니다. 둘을 같은 분기로 뭉치지 않는다.

```ts
try {
  await updateShareLocation(token, location);
} catch (error) {
  if (error instanceof ShareExpiredError) {
    stopSharing();
    return;
  }
  throw error;
}
```

## 오류를 어디서 처리할지

| 실패의 성격                      | 처리하는 곳                                |
|----------------------------------|--------------------------------------------|
| 모든 요청에 공통(상태 코드 변환) | `httpClient` 의 인터셉터                   |
| 그 기능에서만 뜻이 있는 실패     | 도메인의 `api`/`services` 가 클래스로 던짐 |
| 사용자에게 무엇을 보여줄지       | `hooks` 가 상태로 바꾸고 `screens` 가 그림 |

- 잡아서 아무것도 하지 않는 `catch` 를 두지 않는다. 처리할 수 없으면 다시 던진다.
- 처리한 오류를 값으로 바꿀 때는 상태 enum 으로 바꾼다. 화면은 오류 객체가 아니라 상태를 본다.

## react-query 훅의 타입

- `useQuery` 결과를 구조 분해할 때는 `UseQueryResult<데이터 타입, Error>` 를 적는다.
- `data` 는 응답이 오기 전에 `undefined` 다. 훅 안에서 빈 배열 같은 기본값으로 바꿔서 내보내고, 화면이
  `undefined` 를 검사하게 두지 않는다.
- `error` 의 타입은 `Error` 다. 종류별로 다르게 보여줄 때는 `instanceof` 로 좁힌다.
- 쿼리 키는 요청을 결정하는 값을 모두 담는다. 키에 빠진 값이 바뀌면 옛 결과가 그대로 보인다.

```ts
const { data, isError, error }: UseQueryResult<NativeDestination[], Error> = useQuery({
  queryKey: ["places", keyword],
  queryFn: () => searchPlaces(keyword),
});
const places: NativeDestination[] = data ?? [];
const isUnavailable: boolean = isError && error instanceof PlaceSearchUnavailableError;
```

## 테스트에서 API 를 대신하는 법

- 서버를 실제로 부르지 않는다. `jest.mock` 으로 도메인의 `api` 모듈을 대신하고, `services` 와 `hooks` 는 진짜
  코드를 돌린다.
- 대신 넣는 응답에도 응답 타입을 붙인다. 서버 계약이 바뀌면 테스트 데이터에서 컴파일 오류가 나야 한다.
- 성공 한 번만 보지 않는다. 필드가 빠진 응답과 실패(`ApiError`, 네트워크 오류)도 한 번씩 넣어 본다.

```ts
jest.mock("../../../src/splash/api/appInfo");

const serverInfo: ServerInfo = { serverVersion: "1.2.0" };
jest.mocked(requestAppInfo).mockResolvedValue(serverInfo);
```
