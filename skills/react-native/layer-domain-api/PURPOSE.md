# layer-domain-api 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 기능 폴더 규칙 스킬(`layer-features-api`)을 React Native 앱의 도메인 폴더에 맞게 다시 썼습니다.
- 맡는 일: 도메인의 `api`, `services`, `lib`, `types`, `enums` 에 둘 것과 계층 사이의 import 방향을 정합니다.
- 맡지 않는 일: 요청, 응답, 오류의 타입을 적는 법은 `ts-api` 가, 화면은 `layer-domain-screens` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

| 웹 스킬의 내용                                 | 이 스킬                                                |
|------------------------------------------------|--------------------------------------------------------|
| `src/features/<기능>/`                         | `src/<도메인>/`                                        |
| `api/`, `utils/`, `types/`                     | `api/`, `services/`, `lib/`, `types/`, `enums/`        |
| 요청 하나에 파일 하나                          | 자원 하나에 파일 하나                                  |
| queryKey 는 요청 파일의 `queryOptions` 에만    | queryKey 는 `useQuery` 를 부르는 훅에                  |
| 요청 함수는 오류를 잡지 않음                   | 뜻이 있는 실패만 오류 클래스로 바꿔 다시 던짐          |
| 응답 타입은 읽기 전용으로, 빈 값을 채우지 않음 | 응답 DTO 는 `?` 로 적고 `services` 가 앱 타입으로 바꿈 |
| feature 끼리 import 하지 않음                  | 다른 도메인은 같은 계층이나 `types`, `enums` 로만      |
| 변경 요청과 `useMutation` 의 캐시 무효화       | 뺌                                                     |
| OpenAPI 생성 타입                              | 뺌                                                     |
| 없음                                           | 기기 저장 파일을 더함                                  |
| 라이브러리는 공식 문서 모양으로 쓴다           | 뺌. `layer-app-main` 에 있음                           |

- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-features-api` 입니다.
- 변경 요청의 캐시 무효화는 옮겨 온 프로젝트가 `useMutation` 을 쓰지 않아 뺐습니다.
- 읽기 전용 필드는 옮겨 온 프로젝트의 타입이 `readonly` 를 쓰지 않아 뺐습니다.
- `ts-api` 와 겹치는 타입 규칙은 한 줄씩만 적고 자세한 내용은 그 스킬에 맡겼습니다.

## 공식 문서 확인

2026-12-16 에 TanStack Query 5, axios 1, AsyncStorage 2 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

| 스킬의 내용                                        | 확인한 원본                                                       |
|----------------------------------------------------|-------------------------------------------------------------------|
| 조회 함수가 오류를 던져야 실패 상태가 됨           | `TanStack/query` 의 `guides/query-functions.md`                   |
| 조회 함수는 `signal` 을 받고 axios 에 넘길 수 있음 | `TanStack/query` 의 `guides/query-cancellation.md`                |
| 조회 함수가 쓰는 바뀌는 값은 queryKey 에 담음      | `TanStack/query` 의 `guides/query-keys.md`                        |
| `enabled` 와 `skipToken`                           | `TanStack/query` 의 `guides/disabling-queries.md`                 |
| axios 의 `signal` 과 인터셉터                      | `axios/axios` `v1.x` 의 `README.md`                               |
| AsyncStorage 는 문자열만 담음                      | `react-native-async-storage/async-storage` 의 `docs/api/usage.md` |
| AsyncStorage 는 암호화하지 않음                    | `react-native-async-storage/async-storage` 의 `README.md`         |

- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
- AsyncStorage 사용 문서의 주소는 Expo 문서 원본에 적힌 링크를 그대로 썼습니다.
- 옮겨 온 프로젝트는 요청 파일 하나(공유)가 요청 본문과 응답을 요청 파일 안에서 바꿉니다.
- 이 스킬은 나머지 요청 파일의 방식대로 "변환은 `services`"를 규칙으로 적었습니다.
- "경로를 상수로 빼지 않는다", "DTO 로 끝나는 이름", "저장 키를 바꾸기 전에 알린다"는 문서가 아니라 옮겨 온 프로젝트의 규칙입니다.
