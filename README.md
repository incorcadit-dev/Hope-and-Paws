# Hope & Paws

Сайт, где можно опекать животных из приюта и тратить заработанные Wags на угощения для них.

Макет: https://www.figma.com/design/M2WELRdSU8I0XxKYoJtsNI/Hope---Paws-Website

## Структура
- `frontend/` — вёрстка (HTML/CSS/JS)
  - `index.html` — каталог, `login.html` — вход, `pet.html` — страница питомца
  - `css/variables.css` — цвета, шрифты, отступы из Style Guide
  - `css/components/` — header, footer, кнопки, карточки
  - `css/pages/` — стили отдельных страниц
- `backend/` — сервер на Flask + PostgreSQL
  - `app/models.py` — таблицы: users, pets, treats, purchases
  - `app/routes/` — API (`/api/pets`, `/api/pets/<slug>`)

## Запуск

```bash
# 1. PostgreSQL (один раз)
brew install postgresql@17
brew services start postgresql@17
createdb hope_and_paws

# 2. Сервер
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask db init              # только первый раз
flask db migrate -m "init"
flask db upgrade
flask run
```

Сайт и API открываются на http://127.0.0.1:5000
