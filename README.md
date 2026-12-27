# EasyTrade | 모바일 모의투자 및 금융 서비스 QA

2026년 오픈소스 소프트웨어 설계 프로젝트. Kotlin Android 앱과 Spring Boot API를 이용해 가상 잔액으로 주식 검색·모의 매수·매도·관심 종목·포트폴리오를 경험하는 학습용 서비스입니다. 실제 증권 주문을 실행하지 않으며, 실시간 거래 또는 투자 추천 서비스가 아닙니다.

## 구성

```text
Android (Kotlin / Jetpack Compose / Retrofit)
  -> REST / JWT
  -> Spring Boot (Java 21 / JPA / Spring Security)
  -> MySQL (일반) / H2 (격리 QA)
  -> 시세 제공: 한국투자증권 Open API 옵션 / 고정 모의 데이터
```

| 주요 기능 | QA 관점 |
|---|---|
| 계정 및 인증 | 잘못된 인증, 중복 회원가입, 사용자 분리 |
| 주식 검색·시세 | 모의/조회/누락 출처 구분, 없는 종목, 예시 차트 |
| 모의 매매 | 수량·잔액 검증, 거부 거래의 상태 보존, 동시 요청 |
| 포트폴리오 | 수량·평균 단가·잔액·평가손익·누락 시세 |
| 모바일 | 시세 출처 표시, 경계값, API 오류 안내, 민감정보 로그 제거 |

## 실행 및 검증

- [백엔드 실행](backend/README.md) · [Android 실행](android/README.md)
- [QA 재현 절차 및 테스트 매트릭스](qa/README.md)
- [모바일 수동 테스트 체크리스트](qa/mobile-checklist.md)
- [자동화 실행 및 리포트](https://github.com/Ajsjee3/2026-sw-design/actions)

JDK 21, Python 3, Bash, curl이 있다면 루트에서:

```bash
bash qa/run.sh
```

QA는 `127.0.0.1:8081`의 **H2 메모리 DB + 모의 시세**만 대상으로 새 가상 계정을 사용합니다. 외부 배포 서버·실제 자산·증권 주문에는 접근하지 않습니다.
테스트 리포트는 `qa/results/report.json`에 생성됩니다. 성공·실패는 실제 실행 결과를 기준으로 판단합니다.

## 프로젝트의 한계와 이력

- 기본 구현은 교과 프로젝트입니다. 이 QA 개선은 이후 AI 코딩 도구와 함께 진행한 보완입니다.
- 실제 KIS 시세 응답과 MySQL 운영, Android 기기에서의 직접 실행 여부는 각 테스트 기록에서 따로 검증할 항목입니다.
- 실제 거래 체결, 호가·수수료·세금, 역사적 실제 시세 차트는 구현 범위가 아닙니다. 차트는 예시 생성 데이터입니다.
- 모델 생성 답변 평가/모바일 앱 사용성 VOC 조사는 포함하지 않았습니다.
- [기존 기획 문서](1.%20%5BConceptualization%5D%20EasyTrade.md) 및 분석·설계 산출물은 원래 이력을 보존합니다.
