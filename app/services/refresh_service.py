import uuid

from app.abstractions.errors import InvalidRefreshTokenError
from app.abstractions.token import ITokenProvider
from app.abstractions.users import IUserRepository
from app.services._payload import build_access_payload


class RefreshService:
    def __init__(
        self,
        users: IUserRepository,
        tokens: ITokenProvider,
    ) -> None:
        self._users = users
        self._tokens = tokens

    async def refresh(self, refresh_token: str) -> dict:
        payload = self._tokens.decode(refresh_token, expected_type="refresh")
        if not payload or not payload.get("sub"):
            raise InvalidRefreshTokenError("Invalid refresh token")

        try:
            user_id = uuid.UUID(payload["sub"])
        except (ValueError, TypeError) as exc:
            raise InvalidRefreshTokenError("Invalid refresh token") from exc

        user = await self._users.get_by_id(user_id)
        if not user:
            raise InvalidRefreshTokenError("User not found")
        if user.blocked_at is not None:
            raise InvalidRefreshTokenError("User is blocked")

        access = self._tokens.create_access_token(build_access_payload(user))
        new_refresh = self._tokens.create_refresh_token(user.id)
        return {
            "access_token": access,
            "refresh_token": new_refresh,
            "token_type": "bearer",
        }
