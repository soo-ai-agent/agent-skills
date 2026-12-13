# kotlin-controller 의 근거

- 위키 패턴: 없음. 프로젝트에서 쓰던 스킬을 옮겨 왔고, 연결된 패턴 문서는 아직 없습니다.
- 출처: Kotlin + Spring 백엔드 프로젝트에서 쓰던 스킬입니다. 공개 자료가 아니라 링크와 라이선스 표기는 없습니다.
- 맡는 일: `@RestController` 의 요청 변환, 인증 정보 추출, 응답 DTO 변환, HTTP 번역, REST 경로 규약을 정합니다.
- 맡지 않는 일: DTO 의 모양은 `kotlin-dto`, 업무 흐름은 `kotlin-application-service` 가 맡습니다.
- 모델 한정 주의: 없음
