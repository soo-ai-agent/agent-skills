---
name: layer-domain-hooks
description: >-
  React Native 앱 도메인 폴더의 훅(`src/<도메인>/hooks/`) 작성 규칙.
  훅을 언제 만들고, 이름을 어떻게 짓고, 무엇을 돌려주고, 훅끼리 부르지 않고 화면이 잇는 법을 정한다.
  훅을 쓰거나 고치거나 리뷰할 때 사용한다.
  "훅으로 뺄까", "훅 추가", "훅이 훅을 불러도 되나", "훅이 너무 크다", "훅 테스트" 요청에도 사용한다.
applies-to: [react-native]
---

# 훅

훅은 화면이 그릴 값과 누를 때 부를 함수를 만든다.  
상태, 부수 효과, 조회, 화면 이동을 화면과 컴포넌트 대신 맡는다.  
훅 하나는 역할 하나만 맡고, 판단과 계산은 `services` 의 순수 함수에 넘긴다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-screens** - 화면, **layer-domain-api** - 요청과 판단, `layer-domain-hooks-use-*` - React 훅마다의 규칙

## 한눈에

- 맡는 파일: 훅 하나를 담은 `src/<도메인>/hooks/use<이름>.ts`.
- 하는 일: 화면이 그릴 값과 누를 때 부를 함수를 만든다.
- 꼭 지킬 것:
  - 훅 하나는 역할 하나만 맡는다.
  - 훅은 다른 커스텀 훅을 부르지 않는다.
  - 화면이 필요한 훅을 각각 부르고, 한 훅의 결과가 다른 훅에 필요하면 인자로 넘긴다.
  - 훅에는 최소한만 담고, React 없이 쓸 수 있는 판단과 계산은 `services` 로 뺀다.
  - 훅은 태그를 돌려주지 않고, 파일 확장자는 `.ts` 다.
  - 훅 위에 하는 일을 적은 JSDoc 을 둔다.

코드마다 둘 곳은 아래와 같다.

| 이런 코드가 있으면                    | 둘 곳                            |
|---------------------------------------|----------------------------------|
| `useState`, `useEffect`, `useRef`     | 훅                               |
| `useQuery`                            | 조회 훅                          |
| 화면이 보이는 동안만 하는 구독        | `useFocusEffect` 를 부르는 훅    |
| React 를 모르는 판단, 변환, 다음 상태 | `services` 의 순수 함수          |
| 서버 요청, 기기 저장                  | `api`. 훅과 `services` 가 부른다 |
| 태그                                  | 화면과 컴포넌트                  |

## 맡는 파일

### 훅 파일

```ts
export interface PlaceKeyword {
  keyword: string;
  trimmedKeyword: string;
  canClearKeyword: boolean;
  saveKeyword: (keyword: string) => void;
  clearKeyword: () => void;
}

/**
 * 장소 검색어 입력을 갖고 있습니다.
 *
 * @param initialKeyword 처음에 채울 검색어
 * @returns 검색어, 공백을 뺀 검색어와 변경, 지우기 함수
 */
export function usePlaceKeyword(initialKeyword: string): PlaceKeyword {
  const [keyword, saveKeyword] = useState<string>(initialKeyword);
  const clearKeyword = (): void => saveKeyword("");
  const trimmedKeyword: string = keyword.trim();
  const canClearKeyword: boolean = keyword.length > 0;

  return { keyword, trimmedKeyword, canClearKeyword, saveKeyword, clearKeyword };
}
```

- 파일 이름은 훅 이름과 같게 짓는다(`usePlaceKeyword.ts`).
- 이름은 `use` 뒤에 그 훅이 하는 일을 적는다.
- 안에서 훅을 부르지 않는 함수에는 `use` 를 붙이지 않고 `services` 의 함수로 둔다.
- 객체를 돌려주는 훅은 훅 파일에 `export interface` 로 반환 타입을 적는다.
- 값 하나나 함수 하나를 돌려주는 훅은 그 타입을 그대로 반환 타입에 적는다.
- JSDoc 에는 하는 일 한 줄과, 있으면 `@param`, `@returns` 를 적는다.

출처:

- [React 훅 이름은 `use` 로 시작한다][hook-names]
- [React 렌더 중 부르는 함수에 모두 `use` 를 붙이나][use-prefix]

### 훅의 종류

| 종류               | 하는 일                                             | 예                    |
|--------------------|-----------------------------------------------------|-----------------------|
| 상태를 갖는 훅     | 입력값, 열림 상태를 갖고 바꾸는 함수를 준다         | `usePlaceKeyword`     |
| 바깥을 구독하는 훅 | 위치, 뒤로 가기, 타이머를 구독하고 정리한다         | `useUserLocation`     |
| 조회 훅            | `useQuery` 로 받고 그릴 값과 상태로 바꿔 준다       | `usePlaceSearch`      |
| 동작을 하는 훅     | 저장, 보내기를 하고 진행 중에 다시 부른 것을 버린다 | `useHomeSetupForm`    |
| 화면 이동 훅       | `useNavigation` 으로 다른 화면을 여는 함수를 준다   | `useHomeDestinations` |

### 훅끼리 잇기

훅은 다른 커스텀 훅을 부르지 않고, 화면이 훅을 각각 불러 결과를 인자로 넘긴다.

```tsx
const userLocation: UserLocation = useUserLocation();
const homeMap: HomeMap = useHomeMap(userLocation);
const { keyword, trimmedKeyword, saveKeyword }: PlaceKeyword = usePlaceKeyword(initialKeyword);
const { results, searchStatus }: PlaceSearch = usePlaceSearch(trimmedKeyword);
```

- 라이브러리가 주는 훅(`useQuery`, `useFocusEffect`, `useNavigation`)은 훅 안에서 부른다.
- 여러 훅을 불러 모아 돌려주기만 하는 훅을 만들지 않는다.
- 다른 도메인의 훅도 화면이 불러 결과를 넘긴다.
- 같은 훅을 두 곳에서 부르면 상태가 부른 곳마다 따로 생긴다.
- 두 컴포넌트가 같은 값을 봐야 하면 화면이 훅을 한 번 부르고 props 로 넘긴다.

```ts
// 피할 형태 - 훅이 다른 훅을 불러 모은다. 한 훅을 고칠 때 이 훅도 함께 읽어야 한다
export function useHomeScreen(): HomeScreenValues {
  const userLocation: UserLocation = useUserLocation();
  const homeMap: HomeMap = useHomeMap(userLocation);
  return { userLocation, homeMap };
}
```

출처:

- [React 커스텀 훅은 상태가 아니라 상태 로직을 나눈다][share-logic-not-state]

### 훅을 부르는 법

- 훅은 컴포넌트와 훅의 맨 위에서만 부른다.
- 조건문, 반복문, 이른 `return` 뒤, 이벤트 핸들러 안에서 부르지 않는다.
- 훅은 함수 컴포넌트와 훅 안에서만 부르고, 일반 함수에서는 부르지 않는다.

출처:

- [React 훅은 최상위에서만 부른다][hooks-top-level]
- [React 훅은 React 함수에서만 부른다][hooks-react-functions]

### 돌려주는 값

- 그릴 값은 화면이 바로 쓸 수 있는 모양으로 돌려준다.
- 여러 상태 가운데 하나는 상태 enum 이나 판별 유니온으로 돌려주고, `null` 과 `undefined` 로 "없음"을 나타내지 않는다.
- 누를 때 부를 함수(`save`, `open`, `close`)를 훅이 만들어 돌려준다.
- 오류는 오류 객체가 아니라 상태나 `enums` 의 문구로 바꿔 돌려준다.
- 다른 값으로 계산되는 값은 상태에 두지 않고 렌더 중에 계산해 돌려준다.

## 모르는 것

- 화면: 훅은 태그를 돌려주지 않는다.
- 다른 커스텀 훅: 필요한 값은 인자로 받는다.
- 위 계층: 훅은 `screens`, `components` 를 import 하지 않는다.
- 다른 도메인의 `services`, `api`, `lib`: 다른 도메인은 `hooks`, `types`, `enums` 로만 가져온다.

## 위아래와 잇는 자리

- 위: 화면이 훅을 부르고 결과를 컴포넌트에 props 로, 다른 훅에 인자로 넘긴다.
- 아래: 훅이 `services` 의 판단 함수와 `api` 의 요청, 저장 함수를 부른다.
- 화면에서 끝난 뒤 할 일(화면 닫기)은 훅이 콜백 인자로 받는다.

## 판단 기준

| 상황                              | 이렇게 한다                               | 이렇게 하지 않는다                           |
|-----------------------------------|-------------------------------------------|----------------------------------------------|
| 화면에 상태나 효과가 필요하다     | 훅을 만들고 화면이 부른다                 | 화면에 `useState`, `useEffect` 를 쓴다       |
| 한 훅의 결과가 다른 훅에 필요하다 | 화면이 결과를 인자로 넘긴다               | 훅 안에서 다른 훅을 부른다                   |
| 훅이 커졌다                       | 고칠 이유가 다른 일을 다른 훅으로 나눈다  | 줄 수만 보고 나눈다                          |
| 훅 안의 계산이 React 를 모른다    | `services` 의 함수로 빼고 테스트한다      | 훅 안에 계산을 길게 쓴다                     |
| 화면이 보일 때만 구독해야 한다    | `useFocusEffect` 와 `useCallback` 을 쓴다 | `useEffect` 로 구독해 가려진 화면에서도 돈다 |
| 훅의 동작을 테스트한다            | 훅을 부르는 작은 컴포넌트를 그려 검사한다 | 훅 안의 상태를 직접 들여다본다               |

## 테스트

- 테스트는 저장소가 정한 자리에 둔다(예: `__tests__/<도메인>/hooks/<이름>.test.tsx`).
- 훅을 부르는 작은 컴포넌트를 그리고, 훅이 돌려준 값과 함수를 밖의 변수로 받아 검사한다.
- 훅이 기대는 기기 모듈(위치, 권한, 앱 상태)과 `api` 는 대신 넣고, `services` 는 진짜 코드를 돌린다.
- 상태를 바꾸는 호출은 `act` 로 감싼다.

```tsx
let permission: LocationPermission;

function Host(): null {
  permission = useLocationPermission(onDone);
  return null;
}

await act(async () => {
  create(<Host />);
});
```

## 작업 순서

1. 화면이 그릴 값과 부를 함수를 반환 타입으로 먼저 적는다.
2. React 없이 쓸 수 있는 판단은 `services` 에 쓰고 테스트한다.
3. 훅을 쓰고 위에 JSDoc 을 단다.
4. 화면이 훅을 부르고 결과를 컴포넌트와 다른 훅에 넘긴다.
5. 아래 "끝내기 전 검사" 명령과 저장소가 정한 타입 검사, lint, 테스트를 실행한다.

완료 기준: 검사 명령의 마지막 줄이 "통과"다.

## 끝내기 전 검사

```bash
# 저장소 안 어느 폴더에서 돌려도 된다. 마지막 줄이 "통과"면 끝이다.
(
cd "$(git rev-parse --show-toplevel)" || exit 1
hooks=$(ls src/*/hooks/*.ts 2>/dev/null)
[ -n "$hooks" ] || { echo "실패: 훅 파일이 없어 검사하지 못했다"; exit 1; }
failed=0
jsx=$(ls src/*/hooks/*.tsx 2>/dev/null)
if [ -n "$jsx" ]; then
  echo "들어 있다: 훅 폴더에 .tsx 파일이 있다"
  echo "$jsx"
  failed=1
fi
names=$(grep -hoE '^export function use[A-Z][A-Za-z0-9]*' $hooks | sed 's/^export function //' | sort -u)
for file in $hooks; do
  defined=$(grep -cE '^export function use[A-Z]' "$file")
  if [ "$defined" -ne 1 ]; then
    echo "어긋난다: $file 이 내보내는 훅이 ${defined}개다(1개여야 한다)"
    failed=1
  fi
  own=$(grep -hoE '^export function use[A-Z][A-Za-z0-9]*' "$file" | sed 's/^export function //')
  for name in $names; do
    [ "$name" = "$own" ] && continue
    if grep -qE "(^|[^A-Za-z0-9_.])$name[(<]" "$file"; then
      echo "들어 있다: $file 이 다른 커스텀 훅 $name 을 부른다"
      failed=1
    fi
  done
done
if [ "$failed" -eq 0 ]; then
  echo "통과"
else
  echo "실패"
  exit 1
fi
)
```

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                             | 어긋나는 규칙                          |
|--------------------------------------------------|----------------------------------------|
| 훅이 다른 커스텀 훅을 부른다                     | 화면이 훅을 각각 불러 결과를 넘긴다    |
| 여러 훅을 불러 모아 돌려주기만 하는 훅이 있다    | 훅 하나는 역할 하나만 맡는다           |
| 훅을 조건문, 반복문, 이른 `return` 뒤에서 부른다 | 훅은 맨 위에서만 부른다                |
| 훅을 부르지 않는 함수 이름이 `use` 로 시작한다   | 계산은 `services` 의 함수로 둔다       |
| 훅이 태그를 돌려주거나 파일이 `.tsx` 다          | 훅은 값과 함수만 돌려준다              |
| 객체를 돌려주는 훅에 반환 타입 선언이 없다       | 훅 파일에 `export interface` 로 적는다 |
| 훅 위에 JSDoc 이 없다                            | 하는 일을 적은 JSDoc 을 둔다           |
| 훅 안에 React 를 모르는 계산이 길게 있다         | 판단과 계산은 `services` 로 뺀다       |
| 훅이 오류 객체를 그대로 돌려준다                 | 상태나 `enums` 의 문구로 바꿔 돌려준다 |

[hook-names]: https://react.dev/learn/reusing-logic-with-custom-hooks#hook-names-always-start-with-use
[use-prefix]: https://react.dev/learn/reusing-logic-with-custom-hooks#should-all-functions-called-during-rendering-start-with-the-use-prefix
[share-logic-not-state]: https://react.dev/learn/reusing-logic-with-custom-hooks#custom-hooks-let-you-share-stateful-logic-not-state-itself
[hooks-top-level]: https://react.dev/reference/rules/rules-of-hooks#only-call-hooks-at-the-top-level
[hooks-react-functions]: https://react.dev/reference/rules/rules-of-hooks#only-call-hooks-from-react-functions
