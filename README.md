# 2026-herethon-20
2026 여기톤 : HE:REthon 20팀

## 로컬 실행

```bash
source myvenv/bin/activate
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

슈퍼유저 생성 시 이메일, 닉네임, 비밀번호를 입력합니다. 서버 실행 후
`http://127.0.0.1:8000/admin/`에서 생성한 계정으로 로그인할 수 있습니다.

## API 문서

서버 실행 후 아래 주소에서 Swagger 문서를 확인할 수 있습니다.

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

주요 API 경로는 다음과 같습니다.

- 계정/마이페이지: `/api/accounts/signup/`, `/api/accounts/me/`
- 선수 인증: `/api/accounts/athlete-verification/guide/`, `/api/accounts/athlete-verification/`
- 클래스 탐색/개설/관리: `/api/classes/`, `/api/classes/mine/`
- 클래스 운영 정보: `/api/class-images/`, `/api/class-schedules/`, `/api/notices/`
- 예약/출석: `/api/reservations/`, `/api/attendances/`
- 리뷰/찜: `/api/reviews/`, `/api/saved-classes/`
