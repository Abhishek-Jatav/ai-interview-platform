from __future__ import annotations

import uuid

import jwt
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AccessTokenResponse, TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)

    def register(self, payload: UserCreate) -> User:
        existing = self.users.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError("An account with this email already exists.", code="EMAIL_ALREADY_REGISTERED")

        password_hash = hash_password(payload.password)
        return self.users.create(name=payload.name, email=payload.email, password_hash=password_hash)

    def login(self, *, email: str, password: str) -> TokenResponse:
        user = self.users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password.", code="INVALID_CREDENTIALS")

        return TokenResponse(
            access_token=create_access_token(str(user.id)),
            refresh_token=create_refresh_token(str(user.id)),
        )

    def refresh_access_token(self, refresh_token: str) -> AccessTokenResponse:
        """
        Redeems a refresh token for a new access token. Note: this is
        intentionally *not* rotating the refresh token (no server-side
        token store to revoke the old one against yet -- Rules.md ->
        Avoid premature complexity). If token revocation becomes a real
        requirement, that needs a persisted refresh-token table.
        """
        try:
            payload = decode_token(refresh_token)
        except jwt.ExpiredSignatureError as exc:
            raise UnauthorizedError("Session expired, please log in again.", code="TOKEN_EXPIRED") from exc
        except jwt.PyJWTError as exc:
            raise UnauthorizedError("Invalid refresh token.", code="INVALID_TOKEN") from exc

        if payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid token type.", code="INVALID_TOKEN")

        try:
            user_id = uuid.UUID(payload["sub"])
        except (KeyError, ValueError) as exc:
            raise UnauthorizedError("Invalid refresh token.", code="INVALID_TOKEN") from exc

        user = self.users.get_by_id(user_id)
        if user is None:
            raise UnauthorizedError("User account no longer exists.", code="USER_NOT_FOUND")

        return AccessTokenResponse(access_token=create_access_token(str(user.id)))
