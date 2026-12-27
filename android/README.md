# EasyTrade Android

Kotlin · Jetpack Compose · Material 3 · Retrofit. 로그인/회원가입, 홈, 검색·차트, 모의 매매, 보유자산·수익률, 거래내역, 관심종목의 API 연결이 코드에 구현되어 있습니다.

## 로컬 QA

1. Android Studio 및 Android SDK 35, JDK 21을 설치합니다.
2. 백엔드를 QA 프로필로 실행합니다 (`backend/README.md`).
3. Android Studio에서 `android/`를 열고 에뮬레이터를 시작합니다.
4. 디버그 APK를 빌드하고 설치합니다.

```bash
cd android
bash ./gradlew -PeasytradeApiBaseUrl=http://10.0.2.2:8081 assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

`10.0.2.2`는 Android 에뮬레이터에서 호스트의 loopback으로 연결하는 주소입니다. HTTP는 로컬 디버그 빌드에만 허용됩니다. 기본 URL은 종전 HTTPS 배포 주소이며, 실제 서비스 상태는 QA 검증 대상이 아닙니다. QA 시에는 위의 로컬 URL을 명시하세요.

## 검증

```bash
bash ./gradlew testDebugUnitTest
bash ./gradlew -PeasytradeApiBaseUrl=http://10.0.2.2:8081 connectedDebugAndroidTest
```

JVM 테스트는 시세 출처/누락 표기를 검증합니다. 연결 기기 테스트는 Compose 종목 카드 표기를 확인합니다. 기기 실사용 QA와 백엔드 통합은 [체크리스트](../qa/mobile-checklist.md)를 별도로 수행해야 합니다. HTTP BODY/Authorization 로깅은 제거했습니다. 외부 배포와 실제 투자에 사용하지 마세요.
