import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://localhost:5432/hope_and_paws"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
