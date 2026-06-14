"""Authentication: verify Hub bcrypt passwords and issue/validate JWTs."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .config import settings
from .db import login_conn

bearer_scheme = HTTPBearer(auto_error=True)


def verify_password(plain: str, hashed: str | None) -> bool:
    """Check a plaintext password against a stored bcrypt hash ($2b$...)."""
    if not hashed:
        return False
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        # Malformed hash in the DB
        return False


def get_user_by_username(username: str) -> dict | None:
    with login_conn() as conn:
        cur = conn.cursor(as_dict=True)
        cur.execute(
            """
            SELECT id, nombre, cargo, email, password_hash, active,
                   age, phone, role, username
            FROM dbo.hub_funcionarios
            WHERE username = %s
            """,
            (username,),
        )
        return cur.fetchone()


def authenticate(username: str, password: str) -> dict:
    """Return the user dict (without the hash) on success, else raise 401."""
    user = get_user_by_username(username)
    if not user or not verify_password(password, user.get("password_hash")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid username or password")
    if not user.get("active"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Account is inactive")
    user.pop("password_hash", None)  # never leave the backend
    return user


def create_access_token(user: dict) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": (user.get("role") or "").lower(),
        "name": user.get("nombre"),
        "exp": expire,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    """FastAPI dependency: decode the Bearer JWT into the user payload."""
    try:
        payload = jwt.decode(
            creds.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload


def can_see_cost(user: dict) -> bool:
    return (user.get("role") or "").lower() in settings.cost_price_role_set
