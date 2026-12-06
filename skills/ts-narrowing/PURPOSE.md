# ts-narrowing 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 외부 자료에서 옮겨 온 초기 스킬입니다.
- 출처: 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어) 4장을 정리한 스터디 저장소
  [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를 따라
  규칙으로 다시 썼습니다. 원문은 옮기지 않았습니다. 라이선스: 확인하지 못함
- 맡는 일: 타입 가드, 판별 유니온, `never` 검사로 넓은 타입을 분기 안에서 좁히는 규칙을 줍니다.
- 맡지 않는 일: 타입을 선언하고 고르는 일은 `ts-types` 가 맡습니다.
- 모델 한정 주의: 없음
