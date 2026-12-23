---
name: layer-domain-hooks-use-mutation
description: >-
  React Native 앱의 훅에서 서버 데이터나 기기 저장을 바꾸는 규칙.
  변경을 훅의 함수로 두고, 진행 중에 다시 부른 것을 버리고, 끝난 뒤의 일과 실패 알림을 나누는 법, `useMutation` 을 들일 때 지킬 것을 정한다.
  변경 훅을 쓰거나 고치거나 리뷰할 때 사용한다.
  "저장 훅", "useMutation", "두 번 저장된다", "실패 알림 어디에", "저장 뒤 화면 닫기" 요청에도 사용한다.
applies-to: [react-native]
---

# 변경 훅

서버 데이터나 기기 저장을 바꾸는 일을 훅이 어떻게 맡는지 정한다.

> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.<br>
> 함께 보는 스킬: **layer-domain-hooks-use-ref** - 진행 중 표시, **layer-domain-components-button** - 버튼

## 한눈에

- 꼭 지킬 것:
  - 변경은 훅이 준 함수로 하고, 화면과 컴포넌트가 요청 함수나 저장 함수를 직접 부르지 않는다.
  - 훅의 함수는 `services` 를 부르고, 요청 본문과 저장할 값은 `services` 가 만든다.
  - 진행 중에 다시 부른 것은 훅이 버린다.
  - 실패는 훅이나 `services` 가 알림 도구로 알리고, 조용히 삼키지 않는다.
  - 끝난 뒤 그 화면만의 일(화면 닫기)은 훅이 콜백 인자로 받는다.

옮겨 온 프로젝트는 `useMutation` 을 쓰지 않는다.  
아래 "변경 훅" 이 지금 쓰는 모양이고, "`useMutation` 을 들일 때" 는 들이게 되면 지킬 것이다.

## 맡는 일

### 변경 훅

```ts
export function useHomeSetupForm(pick: HomeSetupPick, onSaved: () => void): HomeSetupForm {
  const [detail, saveDetail] = useState<string>("");
  const isSavingRef: RefObject<boolean> = useRef<boolean>(false);

  const save = async (): Promise<void> => {
    if (isSavingRef.current) {
      return;
    }

    isSavingRef.current = true;
    try {
      await saveHomeAddress(pick, detail, onSaved);
    } finally {
      isSavingRef.current = false;
    }
  };

  return { detail, saveDetail, save };
}
```

- 변경과 함께 쓰이는 입력값은 같은 훅에 둔다.
- 진행 중 표시는 ref 에 두고, `try` 와 `finally` 로 감싸 실패해도 반드시 끈다.
- 진행 중이라는 것을 버튼에 보여야 하면 상태에 두고 화면이 `disabled` 로 넘긴다.
- 끝난 뒤 처리할 대상은 상태에 따로 담지 않고, 함수의 인자로 넘긴 값을 쓴다.
- 성공했을 때 할 일과 실패했을 때 알릴 문장은 `services` 가 정한다.
- 화면을 닫는 것처럼 그 화면만의 일은 화면이 만든 함수를 훅이 인자로 받아 부른다.
- 한 번만 실행되어야 하는 일(안내 끝내기)은 "이미 끝냈다" 표시를 ref 에 둔다.

| 끝난 뒤 하는 일                | 두는 곳                                   |
|--------------------------------|-------------------------------------------|
| 실패 알림, 저장한 값 다시 읽기 | 훅과 `services`                           |
| 화면 닫기, 다음 화면으로 가기  | 화면이 만든 함수. 훅이 인자로 받아 부른다 |

### `useMutation` 을 들일 때

조회한 서버 데이터를 바꾸고 그 조회를 다시 받아야 하는 일이 생기면 `useMutation` 을 들인다.  
들이기 전에 사용자에게 알린다.

- 변경은 `mutate()` 로 부른다.
- 다시 받을 조회와 성공, 실패 알림은 훅의 `useMutation({ onSuccess, onError })` 에 둔다.
- 화면 닫기처럼 그 화면만의 일은 부르는 쪽이 `mutate()` 에 넘기는 `onSuccess` 에 둔다.
- `mutate()` 에 넘긴 콜백은 컴포넌트가 사라지면 불리지 않으므로, 알림을 거기에 두지 않는다.
- 끝난 뒤 처리한 대상은 `onSuccess` 의 두 번째 인자로 받는다.
- `mutateAsync` 와 `try`, `catch` 는 결과에 따라 다음 일이 갈릴 때만 쓴다.

출처:

- [TanStack Query Mutations][mutations]
- [TanStack Query 변경 뒤 무효화][invalidations-from-mutations]

```ts
// 피할 형태 - 훅이 실패를 잡고 아무것도 알리지 않는다. 실패해도 성공처럼 보인다
const save = async (): Promise<void> => {
  try {
    await writeHomeAddress(place);
  } catch {
    return;
  }
  onSaved();
};
```

## 판단 기준

| 상황                                | 이렇게 한다                                | 이렇게 하지 않는다                 |
|-------------------------------------|--------------------------------------------|------------------------------------|
| 누르면 저장이나 요청을 한다         | 훅이 준 함수를 화면이 버튼에 넘긴다        | 컴포넌트가 요청 함수를 직접 부른다 |
| 저장 중에 다시 누른다               | 훅이 진행 중 표시를 보고 버린다            | 같은 저장을 두 번 한다             |
| 저장이 실패했다                     | 알림 도구로 알린다                         | 잡고 아무것도 하지 않는다          |
| 저장이 끝나면 화면을 닫는다         | 화면이 만든 함수를 훅이 인자로 받아 부른다 | 훅이 화면 이동을 직접 안다         |
| 끝난 뒤 처리한 대상이 필요하다      | 함수의 인자로 넘긴 값을 쓴다               | 대상을 상태에 따로 담는다          |
| 조회한 값을 바꾸고 다시 받아야 한다 | 사용자에게 알리고 `useMutation` 을 들인다  | 묻지 않고 캐시를 직접 고친다       |

## 적발 신호

리뷰에서 지적할 때는 이 표의 행을 근거로 단다.

| 신호                                                   | 어긋나는 규칙                        |
|--------------------------------------------------------|--------------------------------------|
| 화면이나 컴포넌트가 요청 함수, 저장 함수를 직접 부른다 | 변경은 훅이 준 함수로 한다           |
| 변경 훅이 오류를 잡고 아무것도 알리지 않는다           | 실패는 알림 도구로 알린다            |
| 진행 중에 다시 부르면 같은 변경이 두 번 나간다         | 훅이 진행 중에 다시 부른 것을 버린다 |
| 진행 중 표시를 `finally` 없이 끈다                     | 실패해도 반드시 끈다                 |
| 훅 안에서 요청 본문이나 저장할 값을 만든다             | `services` 가 만든다                 |
| 변경 뒤 처리할 대상을 상태에 담는다                    | 대상은 함수의 인자로 받는다          |
| 성공 알림을 `mutate()` 에 넘긴 `onSuccess` 에서 띄운다 | 알림은 훅의 `onSuccess` 에 둔다      |

[mutations]: https://tanstack.com/query/latest/docs/framework/react/guides/mutations
[invalidations-from-mutations]: https://tanstack.com/query/latest/docs/framework/react/guides/invalidations-from-mutations
