# Hope & Paws

[English](README.md) · **한국어**

보호소 동물을 후원하고, 사이트 화폐 Wags로 동물들에게 간식을 선물할 수 있는 사이트입니다.
가입하면 50 Wags를 받습니다.

디자인: https://www.figma.com/design/M2WELRdSU8I0XxKYoJtsNI/Hope---Paws-Website

## 구조
- `frontend/` — 마크업 (HTML/CSS/JS)
  - `index.html` — 카탈로그, `pet.html?pet=luna` — 동물 상세 페이지
  - `login.html` — 로그인, `register.html` — 회원가입
  - `js/main.js` — 공통 코드 (헤더, 갤러리, 즐겨찾기)
  - `js/catalog.js`, `js/pet.js`, `js/login.js` — 페이지별 코드 (`login.js`는 로그인과 회원가입에 함께 사용)
- `backend/` — FastAPI + SQLAlchemy 서버
  - `run.py` — API
  - `models.py` — 테이블
  - `seed.py` — 테스트용 동물, 간식, 랭킹용 사용자
  - `auth.py` — 비밀번호 해싱

## 실행

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn run:app --reload
```

Windows에서는 `source .venv/bin/activate` 대신 `.venv\Scripts\activate`, `cp` 대신 `copy`를 사용하세요.
Python 3.14에서 테스트했습니다.

사이트 주소는 http://127.0.0.1:8000 입니다. Live Server로도 열 수 있지만
(http://127.0.0.1:5500/frontend/index.html), 8000번 포트의 서버가 실행 중이어야 합니다.

처음 실행하면 데이터베이스가 자동으로 채워집니다. 초기 데이터로 되돌리려면: `python seed.py`
(모든 계정과 구매 기록이 삭제됩니다). 랭킹은 이번 달 기록만 집계하므로, 지난달에 만든 데이터베이스라면 다시 실행하세요.

테스트 계정: `demo@hopeandpaws.org` / `paws1234`

기본 데이터베이스는 SQLite(`backend/hope_and_paws.db` 파일)입니다. PostgreSQL을 쓰려면 `.env`에 `DATABASE_URL`을 추가하고
(예: `postgresql+psycopg://user:password@localhost:5432/hope_and_paws`), `pip install "psycopg[binary]"`를 설치하세요.

## API
- `POST /api/register`, `POST /api/login`, `POST /api/logout`, `GET /api/me`
- `POST /api/me/wags` — 내 계정에 100 Wags 추가
- `GET /api/pets`, `GET /api/pets/{slug}`
- `POST /api/pets/{slug}/favorite`, `POST /api/pets/{slug}/sponsor` — 다시 호출하면 즐겨찾기 해제 / 후원 취소
- `POST /api/pets/{slug}/treats/{id}/buy`
- `GET /api/leaderboard`, `POST /api/subscribe`
