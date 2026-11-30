# 한밭수영장 예매 도우미

대전광역시시설관리공단(djsiseol.or.kr) 수강신청 페이지를 대신 호출해 주는 **파이썬 표준 라이브러리 전용** 웹 서버와, 아이폰 홈 화면에 설치해 쓰는 **PWA** 화면입니다.
외부 패키지가 필요 없어 Render 무료 플랜에 그대로 배포할 수 있습니다.

## 구성 파일

| 파일 | 설명 |
| --- | --- |
| `hanbat_server.py` | 표준 라이브러리(`http.server`, `urllib`, `http.cookiejar`)만 사용하는 서버. PWA 페이지와 API를 함께 제공합니다. |
| `render.yaml` | Render Blueprint. `hanbat-swim-helper` 웹 서비스(무료 플랜, Python 런타임)로 배포합니다. |
| `requirements.txt` | 외부 의존성 없음 (주석만 있는 파일). |

## 기능

- `GET /` — 모바일용 PWA 화면(수강생 아이디·비밀번호, 강좌 코드, 대상 구분 입력)
- `GET /manifest.json` — 홈 화면 설치용 웹 앱 매니페스트
- `POST /api/register` — 로그인 → 강좌 상세에서 보안 토큰·`memno` 추출 → 수강신청 POST → 로그아웃까지 한 번에 처리
  - 요청 본문(JSON): `user_id`, `user_password`, `classcd`(기본 `00008`), `itemcd`(기본 `I000001` 성인 / `I000002` 청소년)
  - 응답(JSON): `{"ok": true|false, "message": "..."}`

## 로컬 실행

```bash
python hanbat_server.py
```

실행하면 같은 와이파이의 아이폰 사파리에서 접속할 수 있는 주소(`http://<내 IP>:8080`)가 출력됩니다.
포트를 바꾸려면 환경 변수 `PORT`를 지정하세요.

## Render 배포

1. Render에서 **New → Blueprint**를 선택하고 이 저장소를 연결합니다.
2. `render.yaml`이 자동으로 인식되어 `hanbat-swim-helper` 서비스가 생성됩니다.
3. 빌드 명령은 없음(`buildCommand: ""`), 시작 명령은 `python hanbat_server.py`이며 `PORT`는 Render가 주입합니다.

배포 후 나온 주소를 아이폰 사파리로 열고 **공유 → 홈 화면에 추가**하면 앱처럼 실행됩니다.

## 주의 사항

- 아이디와 비밀번호는 브라우저에서 서버로 전달되어 해당 요청 처리 중에만 사용되며, 서버는 이를 저장하지 않습니다.
- 무료 플랜은 일정 시간 요청이 없으면 잠들기 때문에, 신청 직전에 페이지를 한 번 열어 서버를 깨워 두는 편이 좋습니다.
- 본인 계정으로 본인이 신청하는 용도로만 사용하세요. 사이트의 이용 정책과 신청 기간을 확인하세요.
