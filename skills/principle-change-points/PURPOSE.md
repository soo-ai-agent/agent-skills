# principle-change-points 의 근거

- 위키 패턴: 없음. 위키가 생기기 전에 외부 자료에서 옮겨 온 초기 스킬입니다.
- 출처: 저장소 주인의 Kotlin 원칙 스킬 `kotlin-principle-change-points` 를 TypeScript 에 맞게 옮겼습니다. 공개 자료가
  아니라 링크와 라이선스 표기는 없습니다.
- 맡는 일: 같은 판단을 한 곳에 모으고, 타입과 enum 빠짐 검사로 컴파일러가 고칠 곳을 짚게 합니다.
- 맡지 않는 일: `never` 검사와 판별 유니온을 쓰는 법은 다루지 않습니다. 그 일은 `ts-narrowing` 이 맡습니다.
- 모델 한정 주의: 없음
