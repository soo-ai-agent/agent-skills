---
name: layer-common-lib
description: >-
  React Native 앱의 공용 도구와 설정(`src/common` 의 `api`, `lib`, `types`, `enums`) 작성 규칙.
  HTTP 모듈, 기기 저장 모듈, 환경 값, 토큰, 알림 도구, 공용 타입이 무엇을 맡고 무엇을 모르는지 정한다.
  이 파일들을 쓰거나 고치거나 리뷰할 때 사용한다.
  "axios 설정", "환경 변수", "API 키", "공용 타입", "토큰 추가", "공용으로 뺄까", "라이브러리 추가" 요청에도 사용한다.
applies-to: [react-native]
---

# 공용 도구와 설정

라이브러리를 이 앱에 맞게 한 번 설정해 두는 곳이다.  
모든 요청이 지나는 HTTP 모듈, 기기 저장 모듈, 환경 값, 모양 토큰, 알림 도구, 여러 도메인이 쓰는 타입을 둔다.  
공용 코드는 도메인과 `src/app` 을 import 하지 않고, 필요한 값은 인자로 받는다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-api** - 요청 파일, **ts-api** - 오류의 타입, **layer-app-main** - 서버 캐시 client

## 한눈에

- 맡는 파일: `src/common/api/`(HTTP 모듈, 기기 저장 모듈), `src/common/lib/`(환경 값, 토큰, 알림 도구), 공용 `types`, `enums`.
- 하는 일: 라이브러리를 한 번 설정해 두고, 여러 도메인이 함께 쓰는 도구와 타입을 둔다.
- 꼭 지킬 것:
  - HTTP 라이브러리 인스턴스는 하나만 만든다.
  - 공통 헤더와 오류 바꾸기는 HTTP 모듈의 인터셉터 한 곳에서 한다.
  - 기기 저장소 라이브러리는 기기 저장 모듈 한 곳만 가져온다.
  - 환경 값은 환경 값 파일 한 곳에서만 읽고, 비밀값을 앱에 넣지 않는다.
  - 공용 코드는 도메인과 `src/app` 을 import 하지 않는다.

## 공용으로 내리는 기준

- 지금 두 도메인 이상이 실제로 쓴다.
- "나중에 쓸 것 같다"는 해당하지 않는다.
- 업무를 모르고, 업무 판단이 섞여 있으면 그 도메인에 남긴다.
- 비슷한 코드 두 개가 서로 다른 방향으로 바뀌고 있으면 합치지 않는다.

## 맡는 파일

### HTTP 모듈

모든 요청이 지나는 모듈 하나다.

```ts
export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function failWithApiError(error: AxiosError): Promise<never> {
  const serverResponse: AxiosResponse | undefined = error.response;
  if (serverResponse) {
    const status: number = serverResponse.status;
    return Promise.reject(new ApiError(status, `${error.config?.url ?? ""} (${status})`));
  }
  return Promise.reject(error);
}

export const httpClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
  headers: { Accept: "application/json" },
});

httpClient.interceptors.request.use(addClientHeaders);
httpClient.interceptors.response.use(keepResponse, failWithApiError);
```

- 인스턴스는 `axios.create` 로 한 번만 만들고, 기본 주소, 제한 시간, 공통 헤더를 여기에 둔다.
- 요청마다 붙는 헤더는 요청 인터셉터 한 곳에서 붙인다.
- 서버가 답한 실패는 응답 인터셉터가 상태 코드를 가진 오류 클래스로 바꿔 던진다.
- 응답이 없는 실패(네트워크 끊김, 제한 시간 초과)는 바꾸지 않고 그대로 던진다.
- 인터셉터는 실패를 기본값이나 다른 응답으로 메우지 않는다.
- 도메인은 이 모듈이 내보낸 `get`, `post` 로만 요청하고, 응답 본문만 돌려받는다.
- 본문은 객체를 그대로 넘기고, `JSON.stringify` 나 `Content-Type` 을 직접 쓰지 않는다.
- API 경로는 이 모듈에 모으지 않고, 요청을 보내는 요청 파일에 적는다.

출처:

- [axios 인스턴스][axios-instance]
- [axios 인터셉터][axios-interceptors]

### 기기 저장 모듈

```ts
export const NOT_STORED: string = "";

export async function readStored(key: string): Promise<string> {
  const raw: string | null = await AsyncStorage.getItem(key);
  return raw ?? NOT_STORED;
}
```

- 기기 저장소 라이브러리는 이 모듈만 가져오고, lint 규칙으로 다른 파일의 import 를 막는다.
- 라이브러리가 돌려주는 `null` 은 이 모듈에서 "저장된 값 없음"을 뜻하는 값으로 바꾼다.
- 저장 키와 저장하는 값의 모양은 이 모듈이 아니라 도메인의 저장 파일이 갖는다.
- 기기 저장소는 암호화되지 않으므로, 비밀값을 새로 넣게 되면 사용자에게 먼저 알린다.

출처:

- [AsyncStorage 소개][async-storage]

### 환경 값

```ts
function pickApiBaseUrl(): string {
  const url: string = process.env.EXPO_PUBLIC_API_BASE_URL ?? "";
  if (url === "") {
    throw new Error("EXPO_PUBLIC_API_BASE_URL 이 비어 있습니다. .env.example 을 복사해 .env 를 만드세요.");
  }
  return url;
}

export const API_BASE_URL: string = pickApiBaseUrl();
```

- `process.env` 는 환경 값 파일 한 곳에서만 읽고, 다른 파일은 그 파일이 내보낸 상수를 쓴다.
- `EXPO_PUBLIC_` 으로 시작하는 값은 빌드한 앱 안에 글자 그대로 들어가 누구나 읽을 수 있다.
- 그래서 비밀 키, 서버의 비밀번호 같은 비밀값을 `EXPO_PUBLIC_` 값이나 코드에 넣지 않는다.
- `process.env.EXPO_PUBLIC_이름` 모양으로만 읽고, 구조 분해나 대괄호로 읽지 않는다.
- 없으면 앱이 동작할 수 없는 값은 시작할 때 무엇을 해야 하는지 적은 오류를 낸다.
- 플랫폼마다 다른 값은 이 파일에서 골라 하나의 상수로 내보낸다.
- `.env` 파일은 저장소에 올리지 않는다.

출처:

- [Expo 환경 변수][expo-env]

### 토큰, 알림, 그 밖의 도구

- 색, 글자 크기, 글꼴, 모서리, 간격, 누르는 영역의 최소 크기는 공용 토큰 모듈 한 곳에 둔다.
- 사용자에게 띄우는 안내와 시스템 확인 창은 공용 알림 도구 한 곳이 띄운다.
- 플랫폼에 따라 달라지는 일은 공용 도구 안에서 가르고, 쓰는 쪽이 플랫폼을 보지 않게 한다.
- 한 파일만 쓰는 숫자(기다리는 시간, 주기)는 공용으로 올리지 않고 쓰는 파일의 상수로 둔다.
- 파일 이름은 `utils.ts`, `helpers.ts` 대신 담은 대상으로 짓는다.

### 공용 타입과 enum

- 두 도메인 이상이 쓰는 타입과 enum 만 공용 `types`, `enums` 에 둔다.
- 한 도메인만 쓰면 그 도메인의 `types`, `enums` 에 둔다.
- 화면 이름과 params 를 적는 param list 타입은 공용 `types` 에 둔다.
- 공용 `types` 와 `enums` 는 서로만 가져온다.

## 모르는 것

- 업무 기능: 공용 코드는 도메인과 `src/app` 을 import 하지 않는다.
- 화면의 문장: HTTP 모듈은 오류를 안내 문장으로 바꾸지 않고, 문장은 도메인이 고른다.
- 저장 키와 API 경로: 도메인의 저장 파일과 요청 파일이 갖는다.
- 서버 캐시 client: `src/app` 의 provider 설정 파일이 만든다.

## 위아래와 잇는 자리

- 위: 도메인의 `api` 파일이 HTTP 모듈과 기기 저장 모듈을 부른다.
- 위: 도메인의 훅과 `services` 가 알림 도구를, 스타일 파일이 토큰을 가져온다.
- 아래: 라이브러리만 가져온다.

## 판단 기준

| 상황                                       | 이렇게 한다                                      | 이렇게 하지 않는다                    |
|--------------------------------------------|--------------------------------------------------|---------------------------------------|
| 두 도메인 이상이 실제로 쓰고 업무를 모른다 | 공용 코드로 올린다                               | 도메인마다 복사해 둔다                |
| 지금 한 도메인만 쓴다                      | 그 도메인에 둔다                                 | "나중에 쓸 것 같아서" 공용으로 올린다 |
| 라이브러리 설정이 필요하다                 | 공용 파일 하나에서 한 번 만든다                  | 쓰는 곳마다 인스턴스를 만든다         |
| 모든 요청에 헤더가 붙어야 한다             | 요청 인터셉터 한 곳에서 붙인다                   | 요청 함수마다 헤더를 적는다           |
| 상태 코드에 따라 다르게 처리한다           | 도메인의 요청 파일이 오류 클래스로 바꿔 던진다   | HTTP 모듈에 도메인별 분기를 넣는다    |
| 환경마다 다른 값이 필요하다                | 환경 값 파일에서 읽어 상수로 내보낸다            | 쓰는 곳에서 `process.env` 를 읽는다   |
| 비밀값이 앱에 필요해 보인다                | 사용자에게 알리고 서버가 갖게 한다               | `EXPO_PUBLIC_` 값이나 코드에 넣는다   |
| 라이브러리 설정 옵션을 적는다              | 기본값과 다른 옵션만 적는다                      | 기본값과 같은 옵션도 적어 둔다        |
| 새 라이브러리가 필요해 보인다              | 라이선스와 취약점을 확인해 사용자 승인 뒤 들인다 | 바로 설치한다                         |

## 작업 순서

1. 공용으로 올릴 코드를 쓰는 곳을 모두 검색해 센다.
2. 한 도메인뿐이면 여기서 멈추고 그 도메인에 둔다.
3. 업무 낱말 없이 이름과 인자를 지을 수 있는지 본다.
4. 공용 파일에 쓰고, 쓰던 곳이 새 자리를 가져오게 바꾼 뒤 남은 복사본을 지운다.
5. 분기가 있는 함수에는 테스트를 하나 둔다.
6. 아래 "끝내기 전 검사" 명령과 저장소가 정한 타입 검사, lint, 테스트를 실행한다.

완료 기준: 같은 코드가 저장소에 한 곳에만 있고, 검사 명령의 마지막 줄이 "통과"다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
# 적용한 저장소의 공용 파일 이름으로 바꾼다
http="src/common/api/httpClient.ts"
storage="src/common/api/deviceStorage.ts"
config="src/common/lib/config.ts"
for file in "$http" "$storage" "$config"; do
  [ -f "$file" ] || { echo "실패: $file 이 없어 검사하지 못했다"; exit 1; }
done
failed=0
report() {
  if [ -n "$2" ]; then
    echo "들어 있다: $1"
    echo "$2"
    failed=1
  fi
}
find_src() {
  grep -rnE "$1" src --include='*.ts' --include='*.tsx'
}
report "HTTP 모듈 밖에서 axios 나 fetch 로 요청한다" \
  "$(find_src "from [\"']axios[\"']|(^|[^A-Za-z_.])fetch\(" | grep -v "^$http:")"
report "기기 저장 모듈 밖에서 AsyncStorage 를 import 한다" \
  "$(find_src "from [\"']@react-native-async-storage/async-storage[\"']" | grep -v "^$storage:")"
report "환경 값 파일 밖에서 process.env 를 읽는다" \
  "$(find_src 'process\.env' | grep -v "^$config:")"
domains=$(ls -d src/*/ | sed 's|src/||; s|/||' | grep -v '^common$' | tr '\n' '|' | sed 's/|$//')
report "공용 코드가 도메인이나 app 을 import 한다" \
  "$(grep -rnE "from [\"'](\.\./)+($domains)/" src/common --include='*.ts' --include='*.tsx')"
created=$(find_src 'axios\.create\(' | wc -l)
if [ "$created" -ne 1 ]; then
  echo "어긋난다: HTTP 인스턴스를 만드는 곳이 ${created}곳이다(1곳이어야 한다)"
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

- 비밀값이 코드나 환경 값에 들어갔는지는 명령으로 가릴 수 없어 눈으로 본다.

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                               | 어긋나는 규칙                                |
|--------------------------------------------------------------------|----------------------------------------------|
| 공용 폴더의 파일이 도메인이나 `src/app` 을 import 한다             | 공용 코드는 위 계층을 모른다                 |
| HTTP 라이브러리 인스턴스를 만드는 곳이 둘 이상이다                 | HTTP 모듈은 하나다                           |
| 요청 함수마다 공통 헤더나 기본 주소를 다시 적는다                  | 공통 설정은 HTTP 모듈 한 곳에 둔다           |
| 인터셉터가 실패를 기본값으로 메운다                                | 인터셉터는 실패를 다시 던진다                |
| HTTP 모듈에 도메인의 상태 코드 분기가 있다                         | 뜻이 있는 실패는 도메인의 요청 파일이 바꾼다 |
| `JSON.stringify` 나 `Content-Type` 을 직접 적어 요청 본문을 만든다 | 본문은 HTTP 라이브러리에 맡긴다              |
| 환경 값 파일 밖에서 `process.env` 를 읽는다                        | 환경 값은 한 곳에서만 읽는다                 |
| 비밀 키를 `EXPO_PUBLIC_` 값이나 코드에 넣었다                      | 비밀값을 앱에 넣지 않는다                    |
| `AsyncStorage` 를 기기 저장 모듈 밖에서 가져온다                   | 기기 저장은 공용 모듈 한 곳으로 한다         |
| 한 파일만 쓰는 숫자를 공용 설정으로 올렸다                         | 쓰는 파일의 상수로 둔다                      |
| 묻지 않고 새 라이브러리를 설치했다                                 | 사용자 승인 뒤 들인다                        |

[axios-instance]: https://github.com/axios/axios#creating-an-instance
[axios-interceptors]: https://github.com/axios/axios#interceptors
[async-storage]: https://github.com/react-native-async-storage/async-storage
[expo-env]: https://docs.expo.dev/guides/environment-variables/
