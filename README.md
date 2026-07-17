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

