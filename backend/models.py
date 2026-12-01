from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    wags = Column(Integer, nullable=False, default=50)
    tagline = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True)
    slug = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    species = Column(String(20), nullable=False)
    breed = Column(String(100))
    age = Column(String(30))
    color = Column(String(20))
    photos = Column(JSON, default=list)
    loves = Column(JSON, default=list)
    intro = Column(Text)
    story = Column(JSON, default=list)
    facts = Column(JSON, default=list)
    moments = Column(JSON, default=list)
    really_loves = Column(String(255))
    sponsors = Column(Integer, nullable=False, default=0)
    sponsors_goal = Column(Integer, nullable=False, default=20)


class Treat(Base):
    __tablename__ = "treats"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255))
    category = Column(String(20), nullable=False)
    price = Column(Integer, nullable=False)
    photo = Column(String(100))
    color = Column(String(20))


class PetTreat(Base):
    __tablename__ = "pet_treats"

    pet_id = Column(Integer, ForeignKey("pets.id"), primary_key=True)
    treat_id = Column(Integer, ForeignKey("treats.id"), primary_key=True)
    position = Column(Integer, default=0)
    is_fave = Column(Boolean, default=False)


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    treat_id = Column(Integer, ForeignKey("treats.id"), nullable=False)
    price = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class Favorite(Base):
    __tablename__ = "favorites"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), primary_key=True)


class Sponsorship(Base):
    __tablename__ = "sponsorships"
    __table_args__ = (UniqueConstraint("user_id", "pet_id"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
