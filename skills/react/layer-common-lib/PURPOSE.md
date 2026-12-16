# layer-common-lib 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 프로젝트의 규칙에서 옮겨 온 초기 스킬입니다.
- 출처: 웹 React 앱의 스킬(`layer-shared-lib`)을 React Native 앱에 맞게 다시 썼습니다.
- 맡는 일: HTTP 모듈, 기기 저장 모듈, 환경 값, 토큰, 알림 도구, 공용 타입에 둘 것을 정합니다.
- 맡지 않는 일: 서버 캐시 client 는 `layer-app-main` 이, 도메인의 요청 파일은 `layer-domain-api` 가 맡습니다.
- 모델 한정 주의: 없음

## 웹 스킬에서 바꾼 것

- 로그인 만료(401) 처리와 로그인 확인 함수는 옮겨 온 프로젝트에 로그인이 없어 뺐습니다.
- 오류 문장 함수 한 곳을, 도메인의 요청 파일이 오류 클래스로 바꿔 던지는 것으로 바꿨습니다.
- 토큰을 `localStorage` 에 두지 않는 규칙을, 비밀값을 `EXPO_PUBLIC_` 값과 기기 저장소에 넣지 않는 규칙으로 바꿨습니다.
- 조회 주기 같은 숫자를 설정 한 곳에 모으는 규칙을, 한 파일만 쓰는 숫자는 쓰는 파일의 상수로 두는 것으로 바꿨습니다.
- 서버 캐시 client 와 요청 오류 로그는 뺐습니다.
- 기기 저장 모듈과 환경 값 파일을 더했습니다.
- 이 스킬의 이름은 옮겨 온 프로젝트의 폴더 구조에 맞게 지었고, 웹 스킬의 이름은 `layer-shared-lib` 입니다.

## 공식 문서 확인

2026-12-16 에 React 19, React Native 0.81, React Navigation 7, TanStack Query 5 기준으로 확인했습니다.  
문서 사이트 대신 각 문서의 원본이 있는 공식 GitHub 저장소의 파일을 읽었습니다.

- 인스턴스와 인터셉터: `axios/axios` `v1.x` 의 `README.md`
- `EXPO_PUBLIC_` 값은 빌드한 앱에 글자 그대로 들어간다는 점, 읽는 모양: `expo/expo` `sdk-54` 의 `docs/pages/guides/environment-variables.mdx`
- AsyncStorage 는 암호화하지 않는다는 점: `react-native-async-storage/async-storage` 의 `README.md`
- 옮겨 온 프로젝트의 공용 HTTP 모듈은 `get` 과 `post` 만 내보냅니다.
- 스킬의 링크는 문서 사이트 주소이고, 사이트 화면으로는 확인하지 못했습니다.
