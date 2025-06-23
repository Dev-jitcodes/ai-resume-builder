from fastapi import Depends, Request
from fastapi_users import FastAPIUsers, BaseUserManager, UUIDIDMixin
from fastapi_users.authentication import JWTStrategy, AuthenticationBackend, BearerTransport, CookieTransport
from fastapi_users.db import SQLAlchemyUserDatabase
from auth.models import User
from auth.database import async_session_maker
from typing import AsyncGenerator
from auth.database import get_async_session
import uuid

SECRET = "supersecretjwtkey_1234567890_A1B2C3"

bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")

async def get_user_db() -> AsyncGenerator:
    async with async_session_maker() as session:
        yield SQLAlchemyUserDatabase(User, session)

class UserManager(BaseUserManager[User, uuid.UUID]):
    user_db_model = User
    
    reset_password_token_secret = SECRET

    async def on_after_forgot_password(self, user: User, token: str, request: Request | None = None):
        print(f"[MOCK EMAIL] Password reset for user {user.email}: http://localhost:8000/auth/reset-password?token={token}")

    async def on_after_register(self, user: User, request: Request | None = None):
        print(f"User {user.email} has registered.")


async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)

def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

current_active_user = fastapi_users.current_user(active=True)



# ─────────────────────────────────────────
# User DB
# ─────────────────────────────────────────
async def get_user_db() -> AsyncGenerator[SQLAlchemyUserDatabase, None]:
    async with get_async_session() as session:
        yield SQLAlchemyUserDatabase(User, session)

# ─────────────────────────────────────────
# User Manager
# ─────────────────────────────────────────
class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

async def get_user_manager(user_db=Depends(get_user_db)) -> AsyncGenerator[UserManager, None]:
    yield UserManager(user_db)

# ─────────────────────────────────────────
# Auth Backend (JWT + CookieTransport)
# ─────────────────────────────────────────
cookie_transport = CookieTransport(cookie_name="resume_auth", cookie_max_age=3600)

def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="jwt",
    transport=cookie_transport,
    get_strategy=get_jwt_strategy,
)

# ─────────────────────────────────────────
# FastAPI Users Object
# ─────────────────────────────────────────
fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

# ─────────────────────────────────────────
# Dependency
# ─────────────────────────────────────────
current_active_user = fastapi_users.current_user(active=True)

