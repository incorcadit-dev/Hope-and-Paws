# Hope & Paws

**English** · [한국어](README.ko.md)

A website where you can sponsor shelter animals and spend the Wags you earn on treats for them.

Design: https://www.figma.com/design/M2WELRdSU8I0XxKYoJtsNI/Hope---Paws-Website

## Structure
- `frontend/` — markup (HTML/CSS/JS)
  - `index.html` — catalog, `pet.html?pet=luna` — pet page
  - `login.html` — login, `register.html` — sign up
  - `js/main.js` — shared code (header, gallery, favorites)
  - `js/catalog.js`, `js/pet.js`, `js/login.js` — page scripts (`login.js` handles both login and sign up)
- `backend/` — FastAPI + SQLAlchemy server
  - `run.py` — API
  - `models.py` — tables
  - `seed.py` — test pets, treats and leaderboard users
  - `auth.py` — password hashing

## Running

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn run:app --reload
```

The site opens at http://127.0.0.1:8000. Live Server works too
(http://127.0.0.1:5500/frontend/index.html), but the server on port 8000 must be running.

The database is seeded automatically on first run. To reset it to the initial data: `python seed.py`

Test account: `demo@hopeandpaws.org` / `paws1234`

The default database is SQLite (file `backend/hope_and_paws.db`). To use PostgreSQL, add `DATABASE_URL` to `.env`,
e.g. `postgresql+psycopg://user:password@localhost:5432/hope_and_paws`, and run `pip install "psycopg[binary]"`.

## API
- `POST /api/register`, `POST /api/login`, `POST /api/logout`, `GET /api/me`
- `POST /api/me/wags` — add 100 Wags to your account
- `GET /api/pets`, `GET /api/pets/{slug}`
- `POST /api/pets/{slug}/favorite`, `POST /api/pets/{slug}/sponsor`
- `POST /api/pets/{slug}/treats/{id}/buy`
- `GET /api/leaderboard`, `POST /api/subscribe`
