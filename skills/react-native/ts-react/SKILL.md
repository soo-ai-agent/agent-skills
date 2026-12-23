---
name: ts-react
description: >-
  React/React Native 컴포넌트와 훅의 타입 규칙 - props 와 children, 스타일과 이벤트 핸들러, useState/useRef/
  useCallback/useEffect 의 타입, 커스텀 훅의 반환 모양, 상태를 어디에 둘지. 화면, 컴포넌트, 훅을 만들거나 고칠
  때 사용한다. 서버 통신은 ts-api, 제네릭 컴포넌트의 타입 연산은 ts-generics, React Native 성능과 UI 패턴은
  vercel-react-native-skills 가 맡는다.
---

# React: 컴포넌트와 훅의 타입

화면, 컴포넌트, 훅에 타입을 붙이는 규칙이다. 「우아한 타입스크립트 with 리액트」 8장, 9장, 10장의 주제를
다룬다. 책은 웹(DOM) 기준이라 React Native 에 맞게 바꿨고, CSS-in-JS(11장)와 상태 관리 라이브러리는 이
프로젝트가 쓰지 않아 뺐다.

> **출처** - 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어)를 읽고 정리한 스터디 저장소
> [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를
> 따랐다. 원문을 옮기지 않고, 에이전트가 지킬 규칙으로 다시 썼다. 원본과 자동으로 동기화되지 않는다.
>
> **프로젝트 문서가 앞선다.** 이 스킬과 적용한 저장소의 문서(`README.md`, `docs/`)가 어긋나면 저장소 문서를 따른다.
> 적용한 저장소에 **code-conventions** 스킬이 있으면, 저장소 문서에 없는 관례는 그 스킬을 따른다.

## 한눈에 보기

| 적으려는 것              | 타입                                           |
|--------------------------|------------------------------------------------|
| 자식으로 무엇이든 받는다 | `ReactNode`                                    |
| 눌렀을 때 부르는 함수    | `() => void`                                   |
| 값을 올려 보내는 함수    | `(value: 값 타입) => void`                     |
| 밖에서 넘기는 스타일     | `StyleProp<ViewStyle>`, `StyleProp<TextStyle>` |
| 기본 컴포넌트를 감싼다   | `ComponentProps<typeof TouchableOpacity>`      |
| 뷰를 가리키는 ref        | `useRef<View>(null)`                           |
| 타이머 id                | `ReturnType<typeof setTimeout>`                |

## 컴포넌트

- 컴포넌트는 `function` 선언으로 쓴다. `React.FC` 는 쓰지 않는다.
- props 는 매개변수 자리에서 구조 분해하고 타입을 그 자리에 적는다. 한 줄이 120자를 넘거나 다른 파일에서도
  쓰는 props 만 `interface` 로 뺀다.
- 반환 타입은 `ReactElement` 로 적는다.

```tsx
interface Props {
  title: string;
  body: string;
  children: ReactNode;
}

export function StartupNotice({ title, body, children }: Props): ReactElement {
  return (
    <View style={styles.notice}>
      <Text style={styles.title}>{title}</Text>
      <Text style={styles.body}>{body}</Text>
      {children}
    </View>
  );
}
```

## props

- **필요한 값만 받는다.** 객체를 통째로 넘기지 않고, 그리는 데 쓰는 필드만 받는다.
- **허용 값이 정해진 props 는 enum 으로 받는다.** `string` 으로 받으면 오타가 컴파일을 통과한다.
- **`boolean` props 여러 개가 서로 배타적이면 enum 하나로 합친다.** `isLoading`, `isError`, `isEmpty` 가 동시에
  참일 수 없다면 상태 하나다.
- **콜백은 하는 일로 이름 짓는다.** `onRetry`, `onEnd` 처럼 `on` + 일어난 일이고, 인자는 받는 쪽이 쓰는
  값만 넘긴다.
- **`children` 은 `ReactNode` 다.** `?` 를 붙이지 않는다. 넘길 자식이 없는 자리에는 `<></>` 를 넘긴다.

## 기본 컴포넌트를 감쌀 때

- 감싼 컴포넌트의 props 를 다시 적지 않는다. `ComponentProps<typeof 컴포넌트>` 에서 가져오고, 바꾸는 것만
  `Omit` 으로 빼고 다시 적는다.
- 밖에서 스타일을 받을 때는 `StyleProp<ViewStyle>` 을 쓴다. 스타일 배열에 조건을 넣지 않는다. 상태에 따라 달라지는
  모양은 `.styles.ts` 의 `getXStyle` 함수가 `if` 로 골라 돌려준다.
- 누르는 컴포넌트는 `TouchableOpacity` 를 감싸고 `activeOpacity={PRESSED_OPACITY}` 를 준다.

```tsx
type TouchableProps = ComponentProps<typeof TouchableOpacity>;

type Props = Omit<TouchableProps, "onPress"> & { onRetry: () => void };

export function RetryButton({ onRetry, ...rest }: Props): ReactElement {
  return <TouchableOpacity onPress={onRetry} activeOpacity={PRESSED_OPACITY} {...rest} />;
}
```

## 이벤트 핸들러

- JSX 에 바로 적는 핸들러는 인자 타입을 적지 않는다. 컴포넌트가 정한 타입이 추론된다.
- 따로 뺀 핸들러는 그 이벤트 타입을 `react-native` 에서 가져와 적는다(`GestureResponderEvent`,
  `NativeSyntheticEvent<NativeScrollEvent>`, `LayoutChangeEvent`). `any` 로 받지 않는다.
- 입력값만 필요하면 이벤트 대신 값을 주는 props 를 쓴다(`onChangeText`).

## 훅의 타입

- **`useState`**: 타입 인자를 항상 적는다(`useState<boolean>(false)`).
  "아직 없음"은 `null` 대신 상태 enum 이나 판별 유니온으로 표현한다.
- **`useRef`**: 뷰를 가리킬 때는 `useRef<View>(null)`, 렌더와 무관한 값을 들고 있을 때도 타입 인자를 적는다
  (`useRef<boolean>(false)`).
- **`useCallback`/`useMemo`**: 넘기는 함수의 매개변수와 반환 타입을 적는다. `useMemo` 는 타입 인자도 적는다.
- **`useEffect`**: 정리 함수만 반환한다. `async` 함수를 바로 넘기지 않고, 안에서 부르고 `void` 를 붙인다.
- **의존성 배열은 속이지 않는다.** `exhaustive-deps` 경고를 주석으로 끄지 않는다. 값이 매번 새로 만들어져
  문제라면 그 값을 만드는 쪽을 고친다.

```ts
const [places, setPlaces] = useState<SavedPlace[]>([]);
const hasShownDialog = useRef<boolean>(false);

useEffect(() => {
  void loadAppInfo();
}, [loadAppInfo]);
```

## 커스텀 훅

- 반환값은 **이름 붙은 객체**로 돌려준다. 받는 쪽에서 필요한 것만 꺼내 쓰고, 순서를 외울 필요가 없다.
- 값 하나만 돌려주면 그 값을 그대로 돌려준다. 객체로 감싸지 않는다.
- 튜플로 돌려줄 때는 `as const` 를 붙인다. 없으면 유니온 배열로 추론된다.
- 객체를 돌려주는 훅은 훅 파일에 `export interface` 로 반환 타입을 선언하고 반환 타입으로 적는다. 이름은 훅
  이름에서 `use` 를 뗀 것이고, 이미 있는 이름과 겹치면 `State` 를 붙인다. 받는 쪽은 구조 분해에 그 타입을 적는다.
- **훅에는 최소한만 담는다.** 훅은 상태와 부수 효과를 잇는 곳이다. React 없이 쓸 수 있는 판단과 계산은
  `services` 의 순수 함수로 뺀다. 순수 함수는 훅 없이 테스트된다.

```ts
export interface OnboardingStatusState {
  onboardingStatus: OnboardingStatus;
  endOnboarding: () => void;
}

export function useOnboardingStatus(): OnboardingStatusState {
  const [onboardingStatus, setOnboardingStatus] = useState<OnboardingStatus>(OnboardingStatus.CHECKING);
  const endOnboarding = (): void => setOnboardingStatus(OnboardingStatus.SEEN);
  return { onboardingStatus, endOnboarding };
}
```

## 상태를 어디에 둘지

아래 순서로 내려가며, 앞 단계로 되면 거기서 멈춘다.

1. **계산할 수 있으면 상태로 두지 않는다.** props 나 다른 상태에서 나오는 값은 렌더 중에 계산한다. 상태로
   복사하면 둘이 어긋난다.
2. **쓰는 컴포넌트 안에 둔다.** 한 화면만 쓰는 상태는 그 화면(의 훅)에 둔다.
3. **함께 쓰는 가장 가까운 부모로 올린다.** 형제가 같이 쓰면 부모가 들고 props 로 내린다.
4. **서버에서 온 값은 react-query 가 들고 있는다.** `useState` 로 복사하지 않는다.
5. **앱 전체가 쓰는 값만 Context 에 둔다.** 바뀔 계획이 없는 값(색, 상수)은 Context 가 아니라 모듈에서
   가져온다.

상태 값의 타입은 `boolean` 여러 개 대신 enum 하나를 우선한다. 불가능한 조합이 타입에서 사라진다.
