# EasyTrade Backend

Java 21 · Spring Boot 4.0.6 · Spring Data JPA · Spring Security · JWT. 모의투자용 API입니다.

## 로컬 QA (권장)

저장소 루트에서 `bash qa/run.sh`를 실행하면 Spring Boot가 임시 H2 데이터베이스와 고정 모의 시세로 시작하고, Python HTTP 테스트가 실행됩니다. 실제 서비스나 증권 계좌를 연결하지 않습니다.

Android 에뮬레이터로 직접 확인할 때는 다음처럼 서버를 별도로 시작합니다.

```bash
cd backend
SPRING_PROFILES_ACTIVE=qa QA_PORT=8081 bash ./gradlew bootRun
```

## 일반 실행

- JDK 21, MySQL 필요
- MySQL에 `CREATE DATABASE easytrade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
- 환경변수: `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, **`JWT_SECRET`** (실서비스에는 충분히 길고 예측 불가능한 값)
- `bash ./gradlew bootRun`
- `local` 프로필은 H2 파일 DB를 사용합니다. 로컬 개발 전용입니다.

KIS 시세 조회는 `KIS_ENABLED=true`, `KIS_APP_KEY`, `KIS_APP_SECRET`, 필요 시 `KIS_BASE_URL`을 지정합니다. 키를 커밋하지 마세요. 실패하면 제공 가능한 고정 모의 시세를 사용하고 응답에 출처를 표시합니다. 실주문 API는 호출하지 않습니다.

## HTTP API

| API | 설명 |
|---|---|
| POST /api/auth/register, /api/auth/login | 회원가입·JWT 로그인 |
| GET /api/auth/me | 사용자 확인 |
| GET /api/stocks/search?query=005930, /api/stocks/{code} | 종목 검색·조회 |
| GET /api/stocks/popular, /api/stocks/market, /api/stocks/ranking | 목록 |
| GET /api/stocks/{code}/chart?period=1W | 예시 차트 |
| POST /api/trades/buy, /api/trades/sell | 모의 매매 |
| GET /api/trades, /api/portfolio | 거래내역·보유 자산 |
| GET /api/watchlist, POST/DELETE /api/watchlist/{code} | 관심 종목 |

회원가입·로그인 외 API에는 `Authorization: Bearer <token>` 헤더가 필요합니다.

거래 요청 JSON: `{"stockCode":"005930","quantity":10}`

### 가격 데이터 계약

`source`는 `MOCK`(고정 학습용 값), `KIS`(외부 조회 응답), `UNAVAILABLE`(현재 가격 없음)으로 구분됩니다. `UNAVAILABLE`의 숫자 0은 이전 API 호환성을 위한 표식일 뿐 실제 시세가 아닙니다. 순위에서 누락 가격을 제외하며 가격이 0 이하인 거래는 허용하지 않습니다. 포트폴리오의 `valuationComplete=false`이면 전체 평가액과 손익을 신뢰하지 않아야 합니다. 차트는 출처 `SYNTHETIC`으로 표시되는 생성된 예시이며 과거 실제 주가가 아닙니다.
