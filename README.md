# Hope & Paws

**Русский** · [한국어](README.ko.md)

Сайт, где можно опекать животных из приюта и тратить заработанные Wags на угощения для них.

Макет: https://www.figma.com/design/M2WELRdSU8I0XxKYoJtsNI/Hope---Paws-Website

## Структура
- `frontend/` — вёрстка (HTML/CSS/JS)
  - `index.html` — каталог, `pet.html?pet=luna` — страница питомца
  - `login.html` — вход, `register.html` — регистрация
  - `js/main.js` — общий код (шапка, галерея, избранное)
  - `js/catalog.js`, `js/pet.js`, `js/login.js` — код страниц (`login.js` — для входа и регистрации)
- `backend/` — сервер на FastAPI + SQLAlchemy
  - `run.py` — API
  - `models.py` — таблицы
  - `seed.py` — тестовые питомцы, угощения и пользователи для топа
  - `auth.py` — хеширование паролей

## Запуск

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn run:app --reload
```

Сайт открывается на http://127.0.0.1:8000. Через Live Server тоже работает
(http://127.0.0.1:5500/frontend/index.html), но сервер на 8000 должен быть запущен.

При первом запуске база заполняется сама. Сбросить её к начальным данным: `python seed.py`

Тестовый аккаунт: `demo@hopeandpaws.org` / `paws1234`

По умолчанию база — SQLite (файл `backend/hope_and_paws.db`). Для PostgreSQL добавь `DATABASE_URL` в `.env`,
например `postgresql+psycopg://user:password@localhost:5432/hope_and_paws`, и поставь `pip install "psycopg[binary]"`.

## API
- `POST /api/register`, `POST /api/login`, `POST /api/logout`, `GET /api/me`
- `POST /api/me/wags` — начислить себе 100 Wags
- `GET /api/pets`, `GET /api/pets/{slug}`
- `POST /api/pets/{slug}/favorite`, `POST /api/pets/{slug}/sponsor`
- `POST /api/pets/{slug}/treats/{id}/buy`
- `GET /api/leaderboard`, `POST /api/subscribe`
