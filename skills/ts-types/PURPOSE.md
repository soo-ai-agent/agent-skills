# ts-types 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 외부 자료에서 옮겨 온 초기 스킬입니다.
- 출처: 「우아한 타입스크립트 with 리액트」(우아한형제들, 한빛미디어) 2장, 3장, 5장을 정리한 스터디 저장소
  [Coding-Village-Protector/woowahan-ts](https://github.com/Coding-Village-Protector/woowahan-ts) 의 주제를 따라
  규칙으로 다시 썼습니다. 원문은 옮기지 않았습니다. 라이선스: 확인하지 못함
- 맡는 일: 타입/인터페이스/enum 을 선언하고 `any`, 타입 단언, `Record`, `as const` 중 무엇을 쓸지 고르는 규칙을 줍니다.
- 맡지 않는 일: 분기에서 타입을 좁히는 일은 `ts-narrowing`, 제네릭과 타입 연산은 `ts-generics` 가 맡습니다.
- 모델 한정 주의: 없음
