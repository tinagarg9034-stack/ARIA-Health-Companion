from __future__ import annotations

from datetime import (
    datetime,
    timedelta,
    timezone,
)
from typing import (
    Any,
    Dict,
    Optional,
)

import jwt
from jwt import (
    ExpiredSignatureError,
    InvalidTokenError,
)
from loguru import logger
from pydantic import (
    BaseModel,
    Field,
)

from config import settings


# ════════════════════════════════════════════════════════════════════
# JWT Models
# ════════════════════════════════════════════════════════════════════

class TokenPayload(
    BaseModel
):
    sub: str

    email: Optional[
        str
    ] = None

    role: Optional[
        str
    ] = "user"

    token_type: str

    exp: int

    iat: int


class TokenPair(
    BaseModel
):
    access_token: str

    refresh_token: str

    token_type: str = "bearer"

    expires_in: int


# ════════════════════════════════════════════════════════════════════
# JWT Handler
# ════════════════════════════════════════════════════════════════════

class JWTHandler:
    """
    Enterprise-grade JWT infrastructure
    for ARIA Health Companion.

    Responsibilities:
    - access token generation
    - refresh token workflows
    - secure token validation
    - websocket authentication
    - multi-session support
    """

    def __init__(
        self,
    ) -> None:

        self.secret_key = (
            settings.JWT_SECRET_KEY
        )

        self.algorithm = (
            settings.JWT_ALGORITHM
        )

        self.access_expiry = (
            settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )

        self.refresh_expiry = (
            settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )

        logger.success(
            """
            JWTHandler initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Access Token Generation
    # ════════════════════════════════════════════════════════════════

    async def create_access_token(
        self,
        subject: str,
        email: Optional[
            str
        ] = None,
        role: str = "user",
        additional_claims:
        Optional[
            Dict[str, Any]
        ] = None,
    ) -> str:
        """
        Generate secure JWT access token.
        """

        now = datetime.now(
            timezone.utc
        )

        expire = now + timedelta(
            minutes=(
                self.access_expiry
            )
        )

        payload = {
            "sub": subject,
            "email": email,
            "role": role,
            "token_type":
                "access",
            "iat":
                int(
                    now.timestamp()
                ),
            "exp":
                int(
                    expire.timestamp()
                ),
        }

        if additional_claims:

            payload.update(
                additional_claims
            )

        encoded_token = jwt.encode(
            payload,
            self.secret_key,
            algorithm=(
                self.algorithm
            ),
        )

        return encoded_token

    # ════════════════════════════════════════════════════════════════
    # Refresh Token Generation
    # ════════════════════════════════════════════════════════════════

    async def create_refresh_token(
        self,
        subject: str,
    ) -> str:
        """
        Generate long-lived refresh token.
        """

        now = datetime.now(
            timezone.utc
        )

        expire = now + timedelta(
            days=(
                self.refresh_expiry
            )
        )

        payload = {
            "sub": subject,
            "token_type":
                "refresh",
            "iat":
                int(
                    now.timestamp()
                ),
            "exp":
                int(
                    expire.timestamp()
                ),
        }

        encoded_token = jwt.encode(
            payload,
            self.secret_key,
            algorithm=(
                self.algorithm
            ),
        )

        return encoded_token

    # ════════════════════════════════════════════════════════════════
    # Generate Token Pair
    # ════════════════════════════════════════════════════════════════

    async def create_token_pair(
        self,
        subject: str,
        email: Optional[
            str
        ] = None,
        role: str = "user",
    ) -> Dict[str, Any]:
        """
        Generate production-ready
        access + refresh token pair.
        """

        access_token = (
            await self
            .create_access_token(
                subject=subject,
                email=email,
                role=role,
            )
        )

        refresh_token = (
            await self
            .create_refresh_token(
                subject=subject,
            )
        )

        token_pair = TokenPair(
            access_token=(
                access_token
            ),
            refresh_token=(
                refresh_token
            ),
            expires_in=(
                self.access_expiry
                * 60
            ),
        )

        return (
            token_pair
            .model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # Verify JWT Token
    # ════════════════════════════════════════════════════════════════

    async def verify_token(
        self,
        token: str,
        expected_type:
        Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Verify JWT signature + expiration.
        """

        try:

            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[
                    self.algorithm
                ],
            )

            if (
                expected_type
                and payload.get(
                    "token_type"
                )
                != expected_type
            ):

                raise ValueError(
                    "Invalid token type"
                )

            return payload

        except ExpiredSignatureError:

            logger.warning(
                """
                Expired JWT token
                """
            )

            raise ValueError(
                "Token expired"
            )

        except InvalidTokenError:

            logger.warning(
                """
                Invalid JWT token
                """
            )

            raise ValueError(
                "Invalid token"
            )

        except Exception as e:

            logger.exception(
                f"""
                Token verification failed
                error={str(e)}
                """
            )

            raise ValueError(
                "Token validation failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Decode Token Safely
    # ════════════════════════════════════════════════════════════════

    async def decode_token(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        Secure JWT decoding helper.
        """

        return (
            await self
            .verify_token(
                token=token
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Refresh Access Token
    # ════════════════════════════════════════════════════════════════

    async def refresh_access_token(
        self,
        refresh_token: str,
    ) -> Dict[str, Any]:
        """
        Secure refresh-token workflow.
        """

        payload = (
            await self
            .verify_token(
                token=refresh_token,
                expected_type=(
                    "refresh"
                ),
            )
        )

        new_access_token = (
            await self
            .create_access_token(
                subject=(
                    payload["sub"]
                )
            )
        )

        return {
            "access_token":
                new_access_token,
            "token_type":
                "bearer",
            "expires_in":
                self.access_expiry
                * 60,
        }

    # ════════════════════════════════════════════════════════════════
    # WebSocket Token Validation
    # ════════════════════════════════════════════════════════════════

    async def verify_websocket_token(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        WebSocket-safe authentication validation.
        """

        payload = (
            await self
            .verify_token(
                token=token,
                expected_type=(
                    "access"
                ),
            )
        )

        return {
            "authenticated":
                True,
            "user_id":
                payload.get(
                    "sub"
                ),
            "role":
                payload.get(
                    "role"
                ),
        }

    # ════════════════════════════════════════════════════════════════
    # Token Expiry Helper
    # ════════════════════════════════════════════════════════════════

    async def is_token_expired(
        self,
        token: str,
    ) -> bool:
        """
        Check token expiration safely.
        """

        try:

            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[
                    self.algorithm
                ],
                options={
                    "verify_exp":
                        False
                },
            )

            expiration = datetime.fromtimestamp(
                payload["exp"],
                tz=timezone.utc,
            )

            return (
                expiration
                < datetime.now(
                    timezone.utc
                )
            )

        except Exception:

            return True

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate JWT infrastructure.
        """

        try:

            test_token = (
                await self
                .create_access_token(
                    subject="health-check"
                )
            )

            verified = (
                await self
                .verify_token(
                    token=test_token
                )
            )

            return {
                "healthy":
                    bool(
                        verified
                    ),
                "jwt":
                    "operational",
                "algorithm":
                    self.algorithm,
            }

        except Exception as e:

            logger.error(
                f"""
                JWT health check failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "jwt": "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Instance
# ════════════════════════════════════════════════════════════════════

jwt_handler = JWTHandler()