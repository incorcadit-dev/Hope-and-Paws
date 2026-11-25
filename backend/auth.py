import hashlib
import secrets


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200000)
    return salt + "$" + hashed.hex()


def check_password(password, password_hash):
    salt = password_hash.split("$")[0]
    return secrets.compare_digest(hash_password(password, salt), password_hash)
