# 2. 예측 가능성 (Predictability)

출처: Frontend Fundamentals (토스), MIT — https://frontend-fundamentals.com/code-quality/code/

함께 협업하는 동료들이 함수나 컴포넌트의 동작을 얼마나 예측할 수 있는지. 일관적인 규칙을 따르고, 이름·파라미터·반환 값만 보고도 동작을 알 수 있다.

## 목차

- A. 이름 겹치지 않게 관리하기
- B. 같은 종류의 함수는 반환 타입 통일하기
- C. 숨은 로직 드러내기

---

## 이름 겹치지 않게 관리하기

같은 이름을 가지는 함수나 변수는 동일한 동작을 해야 해요. 작은 동작 차이가 코드의 예측 가능성을 낮추고, 코드를 읽는 사람에게 혼란을 줄 수 있어요.

### 📝 코드 예시

어떤 프론트엔드 서비스에서 원래 사용하던 HTTP 라이브러리를 감싸서 새로운 형태로 HTTP 요청을 보내는 모듈을 만들었어요.
공교롭게 원래 HTTP 라이브러리와 새로 만든 HTTP 모듈의 이름은 `http`로 같아요.

```typescript
// http.ts
// 이 서비스는 `http`라는 라이브러리를 쓰고 있어요
import { http as httpLibrary } from "@some-library/http";

export const http = {
  async get(url: string) {
    const token = await fetchToken();

    return httpLibrary.get(url, {
      headers: { Authorization: `Bearer ${token}` }
    });
  }
};
```

```typescript
// fetchUser.ts
// http.ts에서 정의한 http를 가져오는 코드
import { http } from "./http";

export async function fetchUser() {
  return http.get("...");
}
```

### 👃 코드 냄새 맡아보기

#### 예측 가능성

이 코드는 기능적으로 문제가 없지만, 읽는 사람에게 혼란을 줄 수 있어요. `http.get`을 호출하는 개발자는 이 함수가 원래의 HTTP 라이브러리가 하는 것처럼 단순한 GET 요청을 보내는 것으로 예상하지만, 실제로는 토큰을 가져오는 추가 작업이 수행돼요.

오해로 인해서 기대 동작과 실제 동작의 차이가 생기고, 버그가 발생하거나, 디버깅 과정을 복잡하고 혼란스럽게 만들 수 있어요.

### ✏️ 개선해보기

서비스에서 만든 함수에는 라이브러리의 함수명과 구분되는 명확한 이름을 사용해서 함수의 동작을 예측 가능하게 만들 수 있어요.

```typescript
// httpService.ts
// 이 서비스는 `http`라는 라이브러리를 쓰고 있어요
import { http as httpLibrary } from "@some-library/http";

// 라이브러리 함수명과 구분되도록 명칭을 변경했어요.
export const httpService = {
  async getWithAuth(url: string) {
    const token = await fetchToken();

    // 토큰을 헤더에 추가하는 등 인증 로직을 추가해요.
    return httpLibrary.get(url, {
      headers: { Authorization: `Bearer ${token}` }
    });
  }
};
```

```typescript
// fetchUser.ts
// httpService.ts에서 정의한 httpService를 가져오는 코드
import { httpService } from "./httpService";

export async function fetchUser() {
  // 함수명을 통해 이 함수가 인증된 요청을 보내는 것을 알 수 있어요.
  return await httpService.getWithAuth("...");
}
```

이렇게 해서 함수의 이름을 봤을 때 동작을 오해할 수 있는 가능성을 줄일 수 있어요.
다른 개발자가 이 함수를 사용할 때, 서비스에서 정의한 함수라는 것을 인지하고 올바르게 사용할 수 있어요.

또한, `getWithAuth`라는 이름으로 이 함수가 인증된 요청을 보낸다는 것을 명확하게 전달할 수 있어요.

원문: https://frontend-fundamentals.com/code-quality/code/examples/http.html

---

## 같은 종류의 함수는 반환 타입 통일하기

API 호출과 관련된 Hook들처럼 같은 종류의 함수나 Hook이 서로 다른 반환 타입을 가지면 코드의 일관성이 떨어져서, 같이 일하는 동료들이 코드를 읽는 데에 헷갈릴 수 있어요.

### 📝 코드 예시 1: useUser

다음 `useUser` 와 `useServerTime` Hook은 모두 API 호출과 관련된 Hook이에요.

그렇지만 `useUser`는 `@tanstack/react-query`의 `Query` 객체를 반환하고, `useServerTime`은 서버 시간을 가져와서 데이터만 반환해요.

```typescript
import { useQuery } from "@tanstack/react-query";

function useUser() {
  const query = useQuery({
    queryKey: ["user"],
    queryFn: fetchUser
  });

  return query;
}

function useServerTime() {
  const query = useQuery({
    queryKey: ["serverTime"],
    queryFn: fetchServerTime
  });

  return query.data;
}
```

#### 👃 코드 냄새 맡아보기

##### 예측 가능성

서버 API를 호출하는 Hook의 반환 타입이 서로 다르다면, 동료들은 이런 Hook을 쓸 때마다 반환 타입이 무엇인지 확인해야 해요. `Query` 객체를 반환한다면 `data`를 꺼내야 하고, 데이터만 반환한다면 그대로 값을 사용할 수 있죠.

같은 종류의 동작을 하는 코드가 일관적인 규칙에 따르고 있지 않으면 코드를 읽고 쓰는 데 헷갈려요.

#### ✏️ 개선해보기

다음 코드처럼 서버 API를 호출하는 Hook은 일관적으로 `Query` 객체를 반환하게 하면, 팀원들이 코드에 대한 예측 가능성을 높일 수 있어요.

```typescript
import { useQuery } from "@tanstack/react-query";

function useUser() {
  const query = useQuery({
    queryKey: ["user"],
    queryFn: fetchUser
  });

  return query;
}

function useServerTime() {
  const query = useQuery({
    queryKey: ["serverTime"],
    queryFn: fetchServerTime
  });

  return query;
}
```

### 📝 코드 예시 2: checkIsValid

다음 `checkIsNameValid` 와 `checkIsAgeValid`는 모두 이름과 나이가 올바른지 검증하는 함수예요.

```typescript
/** 사용자 이름은 20자 미만이어야 해요. */
function checkIsNameValid(name: string) {
  const isValid = name.length > 0 && name.length < 20;

  return isValid;
}

/** 사용자 나이는 18세 이상 99세 이하의 자연수여야 해요. */
function checkIsAgeValid(age: number) {
  if (!Number.isInteger(age)) {
    return {
      ok: false,
      reason: "나이는 정수여야 해요."
    };
  }

  if (age < 18) {
    return {
      ok: false,
      reason: "나이는 18세 이상이어야 해요."
    };
  }

  if (age > 99) {
    return {
      ok: false,
      reason: "나이는 99세 이하이어야 해요."
    };
  }

  return { ok: true };
}
```

#### 👃 코드 냄새 맡아보기

##### 예측 가능성

유효성 검사 함수의 반환 값이 다르다면, 동료들은 함수를 쓸 때마다 반환 타입을 확인해야 해서 혼란이 생겨요.

특히 [엄격한 불리언 검증](https://typescript-eslint.io/rules/strict-boolean-expressions/)과 같은 기능을 사용하지 않는 경우, 코드의 오류가 생기는 원인이 될 수 있어요.

```typescript
// 이 코드는 이름이 규칙에 맞는지 올바르게 검증해요
if (checkIsNameValid(name)) {
  // ...
}

// 이 함수는 항상 객체 { ok, ... } 를 반환하기 때문에,
// `if` 문 안에 있는 코드가 항상 실행돼요
if (checkIsAgeValid(age)) {
  // ...
}
```

#### ✏️ 개선해보기

다음 코드처럼 유효성 검사 함수가 일관적으로 `{ ok, ... }` 타입의 객체를 반환하게 할 수 있어요.

```typescript
/** 사용자 이름은 20자 미만이어야 해요. */
function checkIsNameValid(name: string) {
  if (name.length === 0) {
    return {
      ok: false,
      reason: "이름은 빈 값일 수 없어요."
    };
  }

  if (name.length >= 20) {
    return {
      ok: false,
      reason: "이름은 20자 이상 입력할 수 없어요."
    };
  }

  return { ok: true };
}

/** 사용자 나이는 18세 이상 99세 이하의 자연수여야 해요. */
function checkIsAgeValid(age: number) {
  if (!Number.isInteger(age)) {
    return {
      ok: false,
      reason: "나이는 정수여야 해요."
    };
  }

  if (age < 18) {
    return {
      ok: false,
      reason: "나이는 18세 이상이어야 해요."
    };
  }

  if (age > 99) {
    return {
      ok: false,
      reason: "나이는 99세 이하이어야 해요."
    };
  }

  return { ok: true };
}
```

> **tip**
>
> 유효성 검사 함수의 반환 타입을 Discriminated Union으로 정의하면, `ok` 값에 따라 `reason`의 존재 유무를 확인할 수 있어요.
>
> ```typescript
> type ValidationCheckReturnType = { ok: true } | { ok: false; reason: string };
>
> function checkIsAgeValid(age: number): ValidationCheckReturnType {
>   if (!Number.isInteger(age)) {
>     return {
>       ok: false,
>       reason: "나이는 정수여야 해요."
>     };
>   }
>   // ...
> }
>
> const isAgeValid = checkIsAgeValid(1.1);
>
> if (isAgeValid.ok) {
>   isAgeValid.reason; // 타입 에러: { ok: true } 타입에는 reason 속성이 없어요
> } else {
>   isAgeValid.reason; // ok가 false일 때만 reason 속성에 접근할 수 있어요
> }
> ```
>
> 이렇게 하면 컴파일러를 통해 불필요한 접근을 예방할 수 있어요.

원문: https://frontend-fundamentals.com/code-quality/code/examples/use-user.html

---

## 숨은 로직 드러내기

함수나 컴포넌트의 이름, 파라미터, 반환 값에 드러나지 않는 숨은 로직이 있다면, 함께 협업하는 동료들이 동작을 예측하는 데에 어려움을 겪을 수 있어요.

### 📝 코드 예시

다음 코드는 사용자의 계좌 잔액을 조회할 때 사용할 수 있는 `fetchBalance` 함수예요. 함수를 호출할 때마다 암시적으로 `balance_fetched`라는 로깅이 이루어지고 있어요.

```typescript
async function fetchBalance(): Promise<number> {
  const balance = await http.get<number>("...");

  logging.log("balance_fetched");

  return balance;
}
```

### 👃 코드 냄새 맡아보기

#### 예측 가능성

`fetchBalance` 함수의 이름과 반환 타입만을 가지고는 `balance_fetched` 라는 로깅이 이루어지는지 알 수 없어요. 그래서 로깅을 원하지 않는 곳에서도 로깅이 이루어질 수 있어요.

또, 로깅 로직에 오류가 발생했을 때 갑자기 계좌 잔액을 가져오는 로직이 망가질 수도 있죠.

### ✏️ 개선해보기

함수의 이름과 파라미터, 반환 타입으로 예측할 수 있는 로직만 구현 부분에 남기세요.

```typescript
async function fetchBalance(): Promise<number> {
  const balance = await http.get<number>("...");

  return balance;
}
```

로깅을 하는 코드는 별도로 분리하세요.

```tsx
<Button
  onClick={async () => {
    const balance = await fetchBalance();
    logging.log("balance_fetched");

    await syncBalance(balance);
  }}
>
  계좌 잔액 갱신하기
</Button>
```

원문: https://frontend-fundamentals.com/code-quality/code/examples/hidden-logic.html
