from flask import Blueprint, abort, request

from ..extensions import db
from ..models import Pet

bp = Blueprint("pets", __name__)


@bp.get("")
def list_pets():
    query = db.select(Pet).order_by(Pet.id)
    species = request.args.get("species")
    if species:
        query = query.where(Pet.species == species)
    pets = db.session.scalars(query).all()
    return [pet.to_dict() for pet in pets]


@bp.get("/<slug>")
def get_pet(slug):
    pet = db.session.scalar(db.select(Pet).where(Pet.slug == slug))
    if pet is None:
        abort(404)
    return pet.to_dict()
