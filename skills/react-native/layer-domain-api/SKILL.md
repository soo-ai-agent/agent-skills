---
name: layer-domain-api
description: >-
  React Native 앱 도메인 폴더의 요청, 기기 저장, 판단과 변환, 타입(`api/`, `services/`, `lib/`, `types/`, `enums/`) 작성 규칙.
  서버 요청 함수, 기기 저장 파일, 응답 DTO 와 앱 타입, React 를 모르는 판단 함수, 계층과 도메인 사이의 import 방향을 정한다.
  요청, 기기 저장, 응답 타입, 판단 함수를 쓰거나 고치거나 리뷰할 때 사용한다.
  "요청 추가", "응답 타입", "DTO", "queryKey", "저장 키", "services 에 둘까", "다른 도메인을 import 해도 되나" 요청에도 사용한다.
applies-to: [react-native]
---

# 요청, 타입, 계산

도메인 하나의 서버 요청과 기기 저장, 화면을 모르는 판단과 변환, 타입을 그 도메인 폴더 안에 둔다.  
화면, 컴포넌트, 훅이 이것을 쓰고, 이것은 화면, 컴포넌트, 훅을 모른다.  
모든 요청이 지나는 HTTP 모듈과 기기 저장 모듈은 공용 코드가 맡는다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **ts-api** - 요청, 응답, 오류의 타입, **layer-domain-screens** - 화면, **code-conventions** - 계층

## 한눈에

- 맡는 파일: `src/<도메인>/` 의 `api/`, `services/`, `lib/`, `types/`, `enums/`.
- 하는 일: 도메인 하나의 서버 요청, 기기 저장, 화면을 모르는 판단과 변환, 타입을 그 도메인 폴더 안에 둔다.
- 꼭 지킬 것:
  - 요청은 공용 HTTP 모듈로만 보내고, 기기 저장은 공용 기기 저장 모듈로만 한다.
  - 요청 함수는 응답 DTO 를 그대로 돌려주고, 앱이 쓰는 모양으로 바꾸는 일은 `services` 가 한다.
  - 요청 함수는 오류를 삼키지 않는다.
  - 응답 DTO 는 서버가 주는 모양 그대로 적고, 서버가 빠뜨릴 수 있는 필드는 선택 필드로 적는다.
  - queryKey 는 `useQuery` 를 부르는 훅에 적고, 요청을 정하는 값을 모두 담는다.
  - 이 폴더들의 파일은 `react`, 화면, 컴포넌트, 훅, `src/app` 을 import 하지 않는다.
  - 다른 도메인은 같은 계층이나 `types`, `enums` 로만 가져온다.

## 도메인 폴더

```text
src/<도메인>/
├─ screens/      화면. params 를 읽고 훅을 불러 그린다
├─ components/   화면 조각. props 로 받은 값을 그린다
├─ hooks/        상태와 부수 효과. 조회(useQuery)도 여기에서 부른다
├─ services/     React 없는 판단과 변환. 요청 본문 만들기, DTO 를 앱 타입으로 바꾸기
├─ api/          서버 요청과 기기 저장
├─ lib/          요청을 부르지 않는 작은 도구와 고정 데이터
├─ types/        타입. 요청과 응답 DTO 는 dto.ts
└─ enums/        enum 과 화면 문구
```

필요한 폴더만 만든다.  
`index.ts` 로 다시 내보내지 않고 파일을 직접 import 한다.

```text
screens -> components -> hooks -> services -> api -> lib -> types, enums
```

- 값은 props 와 인자로 내려가고, 사건은 콜백으로 올라간다.
- 아래 계층은 위 계층을 import 하지 않는다.
- `types` 와 `enums` 는 모든 계층이 가져오고, 둘은 서로만 가져온다.
- 화면과 컴포넌트는 `api` 를 직접 부르지 않고, 훅과 `services` 가 부른다.

폴더를 고르는 순서는 아래와 같다.

1. 화면에 그리는 태그면 화면이나 컴포넌트.
2. 상태, 부수 효과, 조회면 훅.
3. React 없이 쓸 수 있는 판단과 변환이면 `services`.
4. 서버 요청이나 기기 저장이면 `api`.
5. 요청을 부르지 않는 작은 도구나 고정 데이터면 `lib`.
6. 타입이면 `types`, 정해진 값 집합과 화면 문구면 `enums`.

두 폴더에 걸치면 아래 폴더에 둔다.  
아래에 두면 위 폴더가 그것을 쓸 수 있지만, 반대는 import 방향을 깬다.

## 맡는 파일

아래 예시 가운데 일부는 필드와 타입 이름을 줄여 적었다.

### 요청 파일 (`api/<자원>.ts`)

자원 하나에 파일 하나를 두고, 그 자원의 요청 함수를 모은다.

```ts
import { api, ApiError } from "../../common/api/httpClient";
import type { PlaceResponseDto } from "../types/dto";

const SERVER_DOWN_STATUS: number = 503;

export class PlaceSearchDownError extends Error {
  constructor() {
    super("장소 검색을 사용할 수 없습니다.");
    this.name = "PlaceSearchDownError";
  }
}

export async function findPlaces(keyword: string, signal: AbortSignal): Promise<PlaceResponseDto[]> {
  try {
    return await api.get<PlaceResponseDto[]>("/api/places/search", { params: { keyword }, signal });
  } catch (error) {
    if (error instanceof ApiError && error.status === SERVER_DOWN_STATUS) {
      throw new PlaceSearchDownError();
    }
    throw error;
  }
}
```

- 요청은 공용 HTTP 모듈의 `api.get`, `api.post` 로만 보내고, `axios` 를 직접 import 하지 않는다.
- 응답 타입은 `api.get<응답 DTO>(...)` 처럼 제네릭으로 넘기고, `as` 로 단언하지 않는다.
- 경로는 상수로 빼지 않고 요청을 보내는 자리에 문자열로 적는다.
- 경로에 넣는 id 같은 동적 조각은 `encodeURIComponent` 로 감싼다.
- 조회 요청은 `AbortSignal` 을 받아 HTTP 모듈에 넘긴다.
- 상태 코드에 뜻이 있는 실패는 `Error` 하위 클래스로 바꿔 던지고, 그 밖의 오류는 그대로 다시 던진다.
- `catch` 로 잡아 빈 값을 돌려주지 않는다.
- 조회 함수가 오류를 던져야 `useQuery` 가 실패 상태가 된다.
- 요청 함수 하나는 한 종류의 데이터만 받고, 여러 자원을 합친 요청 함수를 만들지 않는다.
- 기본 주소, 제한 시간, 공통 헤더, `ApiError` 로 바꾸는 일은 공용 HTTP 모듈이 맡는다.

출처:

- [TanStack Query 조회 함수][query-functions]
- [TanStack Query 조회 취소][query-cancellation]
- [axios `AbortController`][axios-abort]
- [axios 인터셉터][axios-interceptors]

```ts
// 피할 형태 - 요청 함수가 오류를 삼키고 빈 값을 돌려준다. 화면은 실패를 "결과 없음"으로 그린다
export async function findPlaces(keyword: string): Promise<PlaceResponseDto[]> {
  try {
    return await api.get<PlaceResponseDto[]>("/api/places/search", { params: { keyword } });
  } catch {
    return [];
  }
}
```

### 기기 저장 파일 (`api/<이름>Storage.ts`)

기기에 남기는 값의 저장 키, 읽기, 쓰기, 지우기를 한 파일에 둔다.

```ts
const HOME_ADDRESS_KEY: string = "home-address-v1";
const NO_HOME_ADDRESS: StoredHomeAddress = { status: HomeAddressStatus.NONE };

export async function readHomeAddress(): Promise<StoredHomeAddress> {
  try {
    const raw: string = await readStored(HOME_ADDRESS_KEY);
    if (raw === NOT_STORED) {
      return NO_HOME_ADDRESS;
    }

    const place: unknown = JSON.parse(raw);
    if (!isPlace(place)) {
      return NO_HOME_ADDRESS;
    }

    return { status: HomeAddressStatus.SAVED, place };
  } catch {
    return NO_HOME_ADDRESS;
  }
}
```

- 기기 저장은 공용 기기 저장 모듈의 `readStored`, `writeStored`, `removeStored` 로만 한다.
- `AsyncStorage` 를 직접 import 하지 않는다.
- 저장 키는 그 파일의 상수로 두고, 다른 파일이 같은 키를 다시 적지 않는다.
- 기기 저장소는 문자열만 담으므로 `JSON.stringify` 로 쓰고 `JSON.parse` 로 읽는다.
- 읽은 값은 `unknown` 으로 받아 타입 가드로 확인한 뒤에 쓴다.
- 요청 파일과 달리 저장 파일은 읽기 실패를 잡아 "없음"을 뜻하는 값으로 돌려준다.
- "없음"은 상태 enum 이나 판별 유니온으로, 쓰기의 성공 여부는 `boolean` 으로 돌려준다.
- 저장 키나 저장한 값의 모양을 바꾸면 이미 저장된 값을 읽지 못하므로, 바꾸기 전에 사용자에게 알린다.
- 기기 저장소는 암호화되지 않으므로, 비밀값을 새로 넣게 되면 사용자에게 먼저 알린다.

출처:

- [AsyncStorage 쓰는 법][async-storage-usage]
- [AsyncStorage 소개][async-storage]

### 판단과 변환 (`services/<대상>.ts`)

React 를 모르는 함수다.  
요청 본문을 만들고, 요청 함수를 부르고, 응답 DTO 를 앱이 쓰는 타입으로 바꾸고, 판단한다.

```ts
function makeRouteOption(dto: SafeRouteResponseDto): RouteOption {
  return {
    id: dto.id,
    time: dto.time,
    distance: dto.dist,
    type: dto.type,
    path: dto.path ?? [],
    score: dto.score ?? 0,
    markers: makeRouteMarkers(dto.markers ?? []),
  };
}

export async function findSafeRoutes(origin: LatLng, destination: Place, signal: AbortSignal): Promise<RouteOption[]> {
  const body: RouteRequestDto = makeRequestBody(origin, destination);
  const dtos: SafeRouteResponseDto[] = await loadSafeRoutes(body, signal);
  return dtos.map(makeRouteOption);
}
```

- 응답 DTO 를 화면까지 그대로 내려보내지 않고, 여기에서 앱이 쓰는 타입으로 한 번 바꾼다.
- 선택 필드는 여기에서 빈 문자열, 빈 배열, `0` 으로 채운다.
- 서버가 문자열로 보낸 종류는 타입 가드로 좁히고, 모르는 값은 버린다.
- 실패를 값으로 바꿔야 하면 상태 enum 이 든 판별 유니온으로 돌려준다.
- 인자로 받은 목록과 객체를 제자리에서 고치지 않고 새 값을 만든다.
- 업무 판단은 그 도메인의 `services` 에 두고, 공용 코드로 내리는 계산은 업무를 모르는 계산뿐이다.
- 파일 이름은 `utils.ts`, `helpers.ts` 대신 다루는 대상으로 짓는다(예: `placeSearch.ts`).
- `react` 는 import 하지 않지만, 기기 기능 모듈(위치, 링크 열기, 플랫폼 구분)은 가져올 수 있다.
- 판단 함수는 React 없이 바로 테스트한다.

### 타입과 enum (`types/`, `enums/`)

```ts
export interface AppInfoResponseDto {
  minVersion?: string;
  latestVersion?: string;
  ipCountryCode?: string;
}
```

```ts
export enum RouteType {
  SAFE = "safe",
  MAIN = "main",
  FAST = "fast",
}
```

- 요청과 응답 DTO 는 `types/dto.ts` 에 두고, 이름을 `Dto` 로 끝낸다.
- DTO 의 필드 이름은 서버가 쓰는 이름 그대로 적는다(`owner_secret`).
- 서버가 빠뜨릴 수 있는 필드는 선택 필드(`?`)로 적는다.
- 앱이 쓰는 타입은 DTO 와 따로 두고, "없음"은 판별 유니온으로 적는다.
- 정해진 값 집합은 `enums/` 에 enum 으로 두고, 멤버 이름은 `UPPER_SNAKE_CASE` 로 적는다.
- 서버가 보내는 값의 enum 은 값을 서버 값과 글자 하나까지 같은 문자열로 적는다.
- id 처럼 어떤 문자열이든 올 수 있는 값은 enum 으로 만들지 않고 `string` 으로 둔다.
- 한 도메인만 쓰는 타입은 그 도메인에 두고, 두 도메인 이상이 쓰게 되면 공용 `types`, `enums` 로 올린다.
- 모양이 다른 응답을 빈 값으로 채워 기존 타입처럼 꾸미지 않고, 받은 필드만 가진 타입을 따로 둔다.

```ts
// 피할 형태 - 받는 쪽에서 응답 모양을 짐작해 메운다. 서버와 타입 선언이 어긋났다는 신호다
const places: PlaceResponseDto[] = Array.isArray(response) ? response : (response.places ?? []);
```

## 모르는 것

- 화면, 컴포넌트, 훅: 이 폴더들의 파일은 `react` 를 import 하지 않는다.
- 위 계층: 같은 도메인의 `screens`, `components`, `hooks` 와 `src/app` 을 import 하지 않는다.
- 다른 도메인의 위 계층: 다른 도메인은 같은 계층이나 `types`, `enums` 로만 가져온다.
- queryKey 와 서버 캐시: 훅과 provider 설정 파일이 맡는다.

## 위아래와 잇는 자리

- 위: 훅이 `useQuery` 의 `queryFn` 에서 `services` 나 요청 함수를 부르고, 받은 `signal` 을 넘긴다.
- queryKey 는 그 훅에 적고, 조회 함수가 쓰는 값 가운데 바뀌는 값을 모두 담는다.
- 조건이 맞지 않아 조회하지 않을 때는 `enabled` 나 `skipToken` 을 쓴다.
- `data` 가 오기 전의 기본값(빈 배열)과 오류를 상태로 바꾸는 일은 훅이 한다.
- 아래: 요청 함수는 공용 HTTP 모듈을, 저장 파일은 공용 기기 저장 모듈을 부른다.

```ts
const { data, isError, error }: UseQueryResult<Place[], Error> = useQuery({
  queryKey: ["places", searchedKeyword],
  queryFn: ({ signal }: QueryFunctionContext) => findPlaceList(searchedKeyword, signal),
  enabled: canSearchKeyword(searchedKeyword),
});
const results: Place[] = data ?? [];
const isSearchDown: boolean = error instanceof PlaceSearchDownError;
```

출처:

- [TanStack Query 조회 키][query-keys]
- [TanStack Query 조회 끄기][query-disabling]

## 판단 기준

| 상황                                      | 이렇게 한다                                                | 이렇게 하지 않는다                          |
|-------------------------------------------|------------------------------------------------------------|---------------------------------------------|
| 계산이 React 를 모른다                    | `services` 의 함수로 두고 테스트한다                       | 훅이나 화면 안에 쓴다                       |
| 상태 코드에 따라 다르게 처리한다          | 요청 파일이 오류 클래스로 던지고 훅이 `instanceof` 로 본다 | 상태 코드나 메시지 문자열을 화면까지 올린다 |
| 서버가 필드를 빠뜨릴 수 있다              | DTO 에 `?` 로 적고 `services` 에서 빈 값으로 채운다        | 쓰는 곳마다 `??` 로 메운다                  |
| 같은 도구가 두 도메인에 생겼다            | 업무를 모르면 공용 코드로 내린다                           | 다른 도메인의 `lib` 를 위 계층에서 가져온다 |
| 두 도메인이 같은 업무 판단을 쓴다         | 한 도메인의 `services` 에 두고 `services` 끼리 가져온다    | 업무 판단을 공용 코드로 내린다              |
| 타입을 좁혔더니 테스트 값이 깨진다        | 실제 응답을 다시 보고 타입을 실제 모양에 맞춘다            | 테스트 값을 타입에 맞춰 줄인다              |
| 저장 키나 저장한 값의 모양을 바꾼다       | 바꾸기 전에 사용자에게 알린다                              | 묻지 않고 키를 바꾼다                       |
| 서버의 요청이나 응답 필드가 바뀌어야 한다 | 계획을 먼저 내고 사용자의 답을 받는다                      | 앱 쪽 타입만 먼저 고친다                    |

## 작업 순서

### 쓰기 전

1. 이 일이 어느 도메인에 속하는지 정하고, `src` 에서 같은 업무 낱말의 폴더를 먼저 찾는다.
2. 쓸 서버 주소의 요청과 응답 모양을 서버 코드나 API 문서에서 확인한다.
3. 확인할 수 없으면 짐작해 적지 않고 사용자에게 묻는다.

완료 기준: 도메인 하나가 정해졌고, 응답 DTO 의 필드를 짐작 없이 적을 수 있다.

### 쓰는 순서

1. `types/`, `enums/`: 요청과 응답 DTO, 앱이 쓰는 타입, enum.
2. `api/`: 요청 함수와 기기 저장 함수.
3. `services/`: 변환과 판단 함수, 그리고 그 테스트.

완료 기준: 이 폴더들의 파일이 위 계층과 `react` 를 import 하지 않는다.

### 끝내기 전

1. 아래 "끝내기 전 검사" 명령을 실행한다.
2. diff 를 아래 "적발 신호" 표와 한 줄씩 맞춰 본다.
3. 걸린 줄은 고치고, 남겨야 하면 사용자에게 알린다.
4. 저장소가 정한 타입 검사, lint, 테스트를 실행한다.

완료 기준: 검사 명령의 마지막 줄이 "통과"다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
# 적용한 저장소의 폴더와 공용 모듈 이름으로 바꾼다
lower=$(ls -d src/*/api src/*/services src/*/lib src/*/types src/*/enums 2>/dev/null)
http="src/common/api/httpClient.ts"
storage="src/common/api/deviceStorage.ts"
[ -n "$lower" ] || { echo "실패: 검사할 폴더가 없다"; exit 1; }
failed=0
report() {
  if [ -n "$2" ]; then
    echo "들어 있다: $1"
    echo "$2"
    failed=1
  fi
}
report "요청, 판단, 타입이 react 를 import 한다" \
  "$(grep -rnE "from [\"']react[\"']" $lower)"
report "아래 계층이 화면, 컴포넌트, 훅, app 을 import 한다" \
  "$(grep -rnE "from [\"'][./]+([A-Za-z]+/)?(screens|components|hooks|app)/" $lower)"
report "types, enums 가 다른 계층을 import 한다" \
  "$(grep -rnE "from [\"'][./]+([A-Za-z]+/)?(api|services|lib)/" src/*/types src/*/enums 2>/dev/null)"
report "화면이나 컴포넌트가 api 를 직접 부른다" \
  "$(grep -rnE "from [\"'][./]+([A-Za-z]+/)?api/" src/*/screens src/*/components 2>/dev/null)"
report "공용 HTTP 모듈 밖에서 axios 를 import 한다" \
  "$(grep -rnE "from [\"']axios[\"']" src --include='*.ts' --include='*.tsx' | grep -v "^$http:")"
report "공용 기기 저장 모듈 밖에서 AsyncStorage 를 import 한다" \
  "$(grep -rnE "from [\"']@react-native-async-storage/async-storage[\"']" src | grep -v "^$storage:")"
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

- 요청 함수가 오류를 삼키는지는 명령으로 가릴 수 없어, `api/` 의 `catch` 를 눈으로 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                              | 어긋나는 규칙                                 |
|-------------------------------------------------------------------|-----------------------------------------------|
| 요청 함수가 `catch` 로 잡아 빈 값을 돌려준다                      | 요청 함수는 오류를 삼키지 않는다              |
| 화면, 컴포넌트, 훅이 `axios` 나 `AsyncStorage` 를 직접 부른다     | 공용 HTTP 모듈과 공용 기기 저장 모듈로만 한다 |
| 화면이나 컴포넌트가 `api` 의 함수를 직접 부른다                   | `api` 는 훅과 `services` 가 부른다            |
| `api/`, `services/`, `lib/` 의 파일이 `react` 를 import 한다      | 요청과 판단은 React 를 모른다                 |
| 응답 DTO 가 화면이나 컴포넌트의 props 까지 내려간다               | `services` 에서 앱 타입으로 바꾼다            |
| 서버 응답이나 그 필드에 `as` 를 붙인다                            | 응답 타입을 제네릭으로 넘긴다                 |
| 경로에 넣은 동적 조각에 `encodeURIComponent` 가 없다              | 동적 조각은 감싼다                            |
| queryKey 에 조회 함수가 쓰는 값이 빠져 있다                       | 요청을 정하는 값을 모두 담는다                |
| 응답에 없는 필드를 빈 값으로 채워 다른 타입처럼 쓴다              | 모양이 다르면 타입을 따로 둔다                |
| 읽은 저장 값을 확인하지 않고 타입을 붙여 쓴다                     | `unknown` 으로 받아 타입 가드로 확인한다      |
| 저장 키를 묻지 않고 바꿨다                                        | 바꾸기 전에 사용자에게 알린다                 |
| `services` 함수가 인자에 `sort()`, `push()`, `splice()` 를 부른다 | 인자를 제자리에서 고치지 않는다               |
| 다른 도메인의 위 계층을 아래 계층에서 가져온다                    | 다른 도메인은 같은 계층이나 타입으로 가져온다 |

[query-functions]: https://tanstack.com/query/latest/docs/framework/react/guides/query-functions
[query-cancellation]: https://tanstack.com/query/latest/docs/framework/react/guides/query-cancellation
[query-keys]: https://tanstack.com/query/latest/docs/framework/react/guides/query-keys
[query-disabling]: https://tanstack.com/query/latest/docs/framework/react/guides/disabling-queries
[axios-abort]: https://github.com/axios/axios#abortcontroller
[axios-interceptors]: https://github.com/axios/axios#interceptors
[async-storage-usage]: https://react-native-async-storage.github.io/async-storage/docs/usage
[async-storage]: https://github.com/react-native-async-storage/async-storage
