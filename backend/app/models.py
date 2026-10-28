from datetime import datetime, timezone

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    wags = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)


class Pet(db.Model):
    __tablename__ = "pets"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(20), nullable=False)
    breed = db.Column(db.String(100))
    age = db.Column(db.String(30))
    story = db.Column(db.Text)
    photo = db.Column(db.String(255))
    color = db.Column(db.String(20))
    loves = db.Column(db.JSON, default=list)
    needs_hero = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "slug": self.slug,
            "name": self.name,
            "species": self.species,
            "breed": self.breed,
            "age": self.age,
            "story": self.story,
            "photo": self.photo,
            "color": self.color,
            "loves": self.loves or [],
            "needs_hero": self.needs_hero,
        }


class Treat(db.Model):
    __tablename__ = "treats"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    icon = db.Column(db.String(50))

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price, "icon": self.icon}


class Purchase(db.Model):
    __tablename__ = "purchases"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id"), nullable=False)
    treat_id = db.Column(db.Integer, db.ForeignKey("treats.id"), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)
