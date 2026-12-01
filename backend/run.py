import os
import re
from datetime import datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Path as PathParam, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from auth import check_password, hash_password
from database import Base, SessionLocal, engine, get_db
from models import Favorite, Pet, PetTreat, Purchase, Sponsorship, Subscriber, Treat, User
from seed import fill_database

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MAX_ID = 2**31 - 1

Base.metadata.create_all(engine)
with SessionLocal() as db:
    if db.query(Pet).count() == 0:
        fill_database(db)

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "dev-secret"))
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Without "Remember me" the cookie must disappear when the browser closes
@app.middleware("http")
async def forget_session(request: Request, call_next):
    response = await call_next(request)
    if request.scope.get("session", {}).get("remember") is False and "set-cookie" in response.headers:
        response.headers["set-cookie"] = re.sub(r"Max-Age=\d+; ?", "", response.headers["set-cookie"])
    return response


class RegisterForm(BaseModel):
    name: str = Field(max_length=100)
    email: str = Field(max_length=255)
    password: str = Field(max_length=128)


class LoginForm(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=128)
    remember: bool = True


class SubscribeForm(BaseModel):
    email: str = Field(max_length=255)


def is_email(text):
    return EMAIL_PATTERN.fullmatch(text) is not None


def get_initials(name):
    words = [word for word in name.split() if word[0].isalpha()]
    return "".join(word[0] for word in words[:2]).upper()


def get_user(request, db):
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    return db.get(User, user_id)


def need_user(request, db):
    user = get_user(request, db)
    if user is None:
        raise HTTPException(status_code=401, detail="Please sign in first")
    return user


def find_pet(slug, db):
    pet = db.query(Pet).filter(Pet.slug == slug).first()
    if pet is None:
        raise HTTPException(status_code=404, detail="Pet not found")
    return pet


def month_start():
    now = datetime.now()
    return datetime(now.year, now.month, 1)


def spent_this_month(user_id, db):
    total = (
        db.query(func.sum(Purchase.price))
        .filter(Purchase.user_id == user_id, Purchase.created_at >= month_start())
        .scalar()
    )
    return total or 0


def is_favorite(user, pet, db):
    if user is None:
        return False
    return db.get(Favorite, (user.id, pet.id)) is not None


def pet_short(pet, user, db):
    return {
        "slug": pet.slug,
        "name": pet.name,
        "species": pet.species,
        "breed": pet.breed,
        "age": pet.age,
        "color": pet.color,
        "photos": pet.photos,
        "loves": pet.loves,
        "is_favorite": is_favorite(user, pet, db),
    }


@app.post("/api/register")
def register(form: RegisterForm, request: Request, db: Session = Depends(get_db)):
    name = form.name.strip()
    email = form.email.strip().lower()
    if not name or not email or len(form.password) < 6:
        raise HTTPException(status_code=400, detail="Fill in all fields, password must be at least 6 characters")
    if not is_email(email):
        raise HTTPException(status_code=400, detail="Enter a valid email")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="This email is already registered")

    user = User(name=name, email=email, password_hash=hash_password(form.password), wags=50)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="This email is already registered")
    request.session.clear()
    request.session["user_id"] = user.id
    return {"ok": True}


@app.post("/api/login")
def login(form: LoginForm, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.email.strip().lower()).first()
    if user is None or not check_password(form.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Wrong email or password")
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["remember"] = form.remember
    return {"ok": True}


@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@app.get("/api/me")
def me(request: Request, db: Session = Depends(get_db)):
    user = get_user(request, db)
    if user is None:
        return {"logged_in": False}
    return {
        "logged_in": True,
        "name": user.name,
        "initials": get_initials(user.name),
        "wags": user.wags,
    }


@app.post("/api/me/wags")
def add_wags(request: Request, db: Session = Depends(get_db)):
    user = need_user(request, db)
    db.execute(update(User).where(User.id == user.id).values(wags=User.wags + 100))
    db.commit()
    return {"wags": user.wags}


@app.get("/api/pets")
def list_pets(request: Request, db: Session = Depends(get_db)):
    user = get_user(request, db)
    pets = db.query(Pet).order_by(Pet.id).all()
    return [pet_short(pet, user, db) for pet in pets]


@app.get("/api/pets/{slug}")
def get_pet(slug: str, request: Request, db: Session = Depends(get_db)):
    user = get_user(request, db)
    pet = find_pet(slug, db)

    gifted = []
    is_sponsor = False
    if user is not None:
        rows = db.query(Purchase.treat_id).filter(Purchase.user_id == user.id, Purchase.pet_id == pet.id).all()
        gifted = [row[0] for row in rows]
        is_sponsor = (
            db.query(Sponsorship).filter(Sponsorship.user_id == user.id, Sponsorship.pet_id == pet.id).first()
            is not None
        )

    treats = []
    rows = (
        db.query(Treat, PetTreat)
        .join(PetTreat, PetTreat.treat_id == Treat.id)
        .filter(PetTreat.pet_id == pet.id)
        .order_by(PetTreat.position)
        .all()
    )
    for treat, pet_treat in rows:
        treats.append({
            "id": treat.id,
            "name": treat.name,
            "description": treat.description,
            "category": treat.category,
            "price": treat.price,
            "photo": treat.photo,
            "color": treat.color,
            "is_fave": pet_treat.is_fave,
            "gifted": treat.id in gifted,
        })

    data = pet_short(pet, user, db)
    data.update({
        "intro": pet.intro,
        "story": pet.story,
        "facts": pet.facts,
        "moments": pet.moments,
        "really_loves": pet.really_loves,
        "sponsors": pet.sponsors,
        "sponsors_goal": pet.sponsors_goal,
        "is_sponsor": is_sponsor,
        "treats": treats,
    })
    return data


@app.post("/api/pets/{slug}/favorite")
def toggle_favorite(slug: str, request: Request, db: Session = Depends(get_db)):
    user = need_user(request, db)
    pet = find_pet(slug, db)
    favorite = db.get(Favorite, (user.id, pet.id))
    if favorite:
        db.delete(favorite)
        db.commit()
        return {"is_favorite": False}
    db.add(Favorite(user_id=user.id, pet_id=pet.id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return {"is_favorite": True}


@app.post("/api/pets/{slug}/treats/{treat_id}/buy")
def buy_treat(
    slug: str,
    request: Request,
    treat_id: int = PathParam(ge=1, le=MAX_ID),
    db: Session = Depends(get_db),
):
    user = need_user(request, db)
    pet = find_pet(slug, db)
    if db.get(PetTreat, (pet.id, treat_id)) is None:
        raise HTTPException(status_code=404, detail="Treat not found")

    treat = db.get(Treat, treat_id)
    # Check and charge in one query, so parallel requests can't overspend
    charged = db.execute(
        update(User).where(User.id == user.id, User.wags >= treat.price).values(wags=User.wags - treat.price)
    )
    if charged.rowcount == 0:
        db.rollback()
        raise HTTPException(status_code=400, detail="Not enough Wags")

    db.add(Purchase(user_id=user.id, pet_id=pet.id, treat_id=treat.id, price=treat.price))
    db.commit()
    return {"wags": user.wags}


@app.post("/api/pets/{slug}/sponsor")
def sponsor_pet(slug: str, request: Request, db: Session = Depends(get_db)):
    user = need_user(request, db)
    pet = find_pet(slug, db)
    # Pressing the button again cancels the sponsorship
    removed = (
        db.query(Sponsorship).filter(Sponsorship.user_id == user.id, Sponsorship.pet_id == pet.id).delete()
    )
    is_sponsor = removed == 0
    if is_sponsor:
        db.add(Sponsorship(user_id=user.id, pet_id=pet.id))
    step = 1 if is_sponsor else -1
    db.execute(update(Pet).where(Pet.id == pet.id).values(sponsors=Pet.sponsors + step))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return {"is_sponsor": is_sponsor, "sponsors": pet.sponsors, "sponsors_goal": pet.sponsors_goal}


@app.get("/api/leaderboard")
def leaderboard(request: Request, db: Session = Depends(get_db)):
    rows = (
        db.query(Purchase.user_id, func.sum(Purchase.price), func.count(Purchase.id))
        .filter(Purchase.created_at >= month_start())
        .group_by(Purchase.user_id)
        .order_by(func.sum(Purchase.price).desc())
        .limit(5)
        .all()
    )

    top = []
    for user_id, spent, count in rows:
        person = db.get(User, user_id)
        note = person.tagline
        if not note:
            best = (
                db.query(Pet.name)
                .join(Purchase, Purchase.pet_id == Pet.id)
                .filter(Purchase.user_id == user_id)
                .group_by(Pet.name)
                .order_by(func.sum(Purchase.price).desc())
                .first()
            )
            note = best[0] + "’s top fan"
        top.append({
            "name": person.name,
            "initials": get_initials(person.name),
            "treats": count,
            "spent": spent,
            "note": note,
        })

    result = {"top": top, "me": None}
    user = get_user(request, db)
    if user is not None:
        spent = spent_this_month(user.id, db)
        in_top = any(user_id == user.id for user_id, _, _ in rows)
        to_top = 0
        if not in_top:
            to_top = rows[-1][1] - spent + 1 if len(rows) == 5 else 1
        result["me"] = {"spent": spent, "in_top": in_top, "to_top": to_top}
    return result


@app.post("/api/subscribe")
def subscribe(form: SubscribeForm, db: Session = Depends(get_db)):
    email = form.email.strip().lower()
    if not is_email(email):
        raise HTTPException(status_code=400, detail="Enter a valid email")
    if db.query(Subscriber).filter(Subscriber.email == email).first() is None:
        db.add(Subscriber(email=email))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    return {"ok": True}


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
