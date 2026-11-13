from datetime import datetime, timezone

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc)


favorites = db.Table(
    "favorites",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    db.Column("pet_id", db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), primary_key=True),
    db.Column("created_at", db.DateTime(timezone=True), default=utcnow),
)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    wags = db.Column(db.Integer, nullable=False, default=0)
    tagline = db.Column(db.String(100))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    favorite_pets = db.relationship("Pet", secondary=favorites, backref="fans")
    purchases = db.relationship("Purchase", back_populates="user")
    sponsorships = db.relationship("Sponsorship", back_populates="user")
    wag_transactions = db.relationship("WagTransaction", back_populates="user")


class Pet(db.Model):
    __tablename__ = "pets"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(20), nullable=False)
    breed = db.Column(db.String(100))
    age = db.Column(db.String(30))
    emoji = db.Column(db.String(10))
    photo = db.Column(db.String(255))
    color = db.Column(db.String(20))
    story = db.Column(db.Text)
    rescue_story = db.Column(db.Text)
    really_loves = db.Column(db.String(255))
    loves = db.Column(db.JSON, default=list)
    health = db.Column(db.JSON, default=list)
    needs_hero = db.Column(db.Boolean, default=True)
    sponsors_goal = db.Column(db.Integer, nullable=False, default=20)

    timeline = db.relationship(
        "PetTimelineEvent", back_populates="pet", order_by="PetTimelineEvent.position",
        cascade="all, delete-orphan",
    )
    pet_treats = db.relationship("PetTreat", back_populates="pet", cascade="all, delete-orphan")
    sponsorships = db.relationship("Sponsorship", back_populates="pet")

    def to_dict(self):
        return {
            "id": self.id,
            "slug": self.slug,
            "name": self.name,
            "species": self.species,
            "breed": self.breed,
            "age": self.age,
            "emoji": self.emoji,
            "photo": self.photo,
            "color": self.color,
            "story": self.story,
            "rescue_story": self.rescue_story,
            "really_loves": self.really_loves,
            "loves": self.loves or [],
            "health": self.health or [],
            "needs_hero": self.needs_hero,
            "sponsors_goal": self.sponsors_goal,
            "timeline": [event.to_dict() for event in self.timeline],
        }


class PetTimelineEvent(db.Model):
    __tablename__ = "pet_timeline_events"

    id = db.Column(db.Integer, primary_key=True)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=0)
    emoji = db.Column(db.String(10))
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(100))

    pet = db.relationship("Pet", back_populates="timeline")

    def to_dict(self):
        return {"emoji": self.emoji, "title": self.title, "subtitle": self.subtitle}


class Treat(db.Model):
    __tablename__ = "treats"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    category = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    icon = db.Column(db.String(50))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "price": self.price,
            "icon": self.icon,
        }


class PetTreat(db.Model):
    __tablename__ = "pet_treats"

    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id", ondelete="CASCADE"), primary_key=True)
    treat_id = db.Column(db.Integer, db.ForeignKey("treats.id", ondelete="CASCADE"), primary_key=True)
    is_favorite = db.Column(db.Boolean, nullable=False, default=False)

    pet = db.relationship("Pet", back_populates="pet_treats")
    treat = db.relationship("Treat")


class Purchase(db.Model):
    __tablename__ = "purchases"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id"), nullable=False)
    treat_id = db.Column(db.Integer, db.ForeignKey("treats.id"), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, index=True)

    user = db.relationship("User", back_populates="purchases")
    pet = db.relationship("Pet")
    treat = db.relationship("Treat")


class Sponsorship(db.Model):
    __tablename__ = "sponsorships"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey("pets.id"))
    amount_cents = db.Column(db.Integer, nullable=False)
    kind = db.Column(db.String(20), nullable=False, default="monthly")
    status = db.Column(db.String(20), nullable=False, default="active")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)
    cancelled_at = db.Column(db.DateTime(timezone=True))

    user = db.relationship("User", back_populates="sponsorships")
    pet = db.relationship("Pet", back_populates="sponsorships")


class WagTransaction(db.Model):
    __tablename__ = "wag_transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(30), nullable=False)
    purchase_id = db.Column(db.Integer, db.ForeignKey("purchases.id"))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    user = db.relationship("User", back_populates="wag_transactions")
