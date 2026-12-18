from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import httpx
from google.auth.transport import requests
from google.oauth2 import id_token
from loguru import logger
from pydantic import BaseModel, Field

from auth.jwt_handler import (
    jwt_handler,
)
from config import settings


# ════════════════════════════════════════════════════════════════════
# OAuth Models
# ════════════════════════════════════════════════════════════════════

class GoogleUser(
    BaseModel
):
    google_id: str

    email: str

    full_name: str

    profile_image: Optional[
        str
    ] = None

    verified_email: bool = False

    locale: Optional[
        str
    ] = None


class OAuthSession(
    BaseModel
):
    access_token: str

    refresh_token: str

    token_type: str = "bearer"

    expires_in: int

    user: Dict[str, Any]

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Google OAuth Handler
# ════════════════════════════════════════════════════════════════════

class GoogleOAuthHandler:
    """
    Enterprise-grade Google OAuth
    authentication infrastructure.

    Responsibilities:
    - Google login
    - token verification
    - OAuth redirects
    - profile retrieval
    - secure session handling
    """

    GOOGLE_AUTH_URL = (
        "https://accounts.google.com/o/oauth2/v2/auth"
    )

    GOOGLE_TOKEN_URL = (
        "https://oauth2.googleapis.com/token"
    )

    def __init__(
        self,
    ) -> None:

        self.client_id = (
            settings
            .GOOGLE_CLIENT_ID
        )

        self.client_secret = (
            settings
            .GOOGLE_CLIENT_SECRET
        )

        self.redirect_uri = (
            settings
            .GOOGLE_REDIRECT_URI
        )

        logger.success(
            """
            GoogleOAuthHandler initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Generate Google OAuth URL
    # ════════════════════════════════════════════════════════════════

    async def generate_auth_url(
        self,
        state: Optional[
            str
        ] = None,
    ) -> str:
        """
        Secure Google OAuth redirect URL.
        """

        query_params = {
            "client_id":
                self.client_id,
            "redirect_uri":
                self.redirect_uri,
            "response_type":
                "code",
            "scope":
                (
                    "openid "
                    "email "
                    "profile"
                ),
            "access_type":
                "offline",
            "prompt":
                "consent",
        }

        if state:

            query_params[
                "state"
            ] = state

        auth_url = (
            f"""
            {self.GOOGLE_AUTH_URL}
            ?{urlencode(query_params)}
            """
            .replace("\n", "")
            .strip()
        )

        return auth_url

    # ════════════════════════════════════════════════════════════════
    # Exchange OAuth Code
    # ════════════════════════════════════════════════════════════════

    async def exchange_code_for_tokens(
        self,
        authorization_code: str,
    ) -> Dict[str, Any]:
        """
        Exchange OAuth code securely.
        """

        try:

            payload = {
                "code":
                    authorization_code,
                "client_id":
                    self.client_id,
                "client_secret":
                    self.client_secret,
                "redirect_uri":
                    self.redirect_uri,
                "grant_type":
                    "authorization_code",
            }

            async with httpx.AsyncClient(
                timeout=15.0
            ) as client:

                response = (
                    await client.post(
                        self
                        .GOOGLE_TOKEN_URL,
                        data=payload,
                    )
                )

            response.raise_for_status()

            return response.json()

        except Exception as e:

            logger.exception(
                f"""
                Google token exchange failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Google OAuth failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Verify Google ID Token
    # ════════════════════════════════════════════════════════════════

    async def verify_google_token(
        self,
        google_token: str,
    ) -> Dict[str, Any]:
        """
        Production-grade Google token validation.
        """

        try:

            token_info = (
                await self
                ._verify_token_async(
                    google_token
                )
            )

            user = GoogleUser(
                google_id=(
                    token_info["sub"]
                ),
                email=(
                    token_info["email"]
                ),
                full_name=(
                    token_info.get(
                        "name",
                        ""
                    )
                ),
                profile_image=(
                    token_info.get(
                        "picture"
                    )
                ),
                verified_email=(
                    token_info.get(
                        "email_verified",
                        False,
                    )
                ),
                locale=(
                    token_info.get(
                        "locale"
                    )
                ),
            )

            return (
                user.model_dump()
            )

        except Exception as e:

            logger.exception(
                f"""
                Google token verification failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Invalid Google token"
            )

    # ════════════════════════════════════════════════════════════════
    # Async Google Token Verification
    # ════════════════════════════════════════════════════════════════

    async def _verify_token_async(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        Async-safe Google verification wrapper.
        """

        return await self._run_in_thread(
            id_token.verify_oauth2_token,
            token,
            requests.Request(),
            self.client_id,
        )

    # ════════════════════════════════════════════════════════════════
    # Generate JWT Session
    # ════════════════════════════════════════════════════════════════

    async def generate_google_session(
        self,
        google_user:
        Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate authenticated JWT session.
        """

        tokens = (
            await jwt_handler
            .create_token_pair(
                subject=(
                    google_user[
                        "google_id"
                    ]
                ),
                email=(
                    google_user[
                        "email"
                    ]
                ),
                role="user",
            )
        )

        session = OAuthSession(
            access_token=(
                tokens[
                    "access_token"
                ]
            ),
            refresh_token=(
                tokens[
                    "refresh_token"
                ]
            ),
            expires_in=(
                tokens[
                    "expires_in"
                ]
            ),
            user=google_user,
        )

        return (
            session
            .model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # OAuth Profile Retrieval
    # ════════════════════════════════════════════════════════════════

    async def retrieve_google_profile(
        self,
        google_token: str,
    ) -> Dict[str, Any]:
        """
        Retrieve verified Google profile.
        """

        verified_user = (
            await self
            .verify_google_token(
                google_token
            )
        )

        return {
            "provider":
                "google",
            "profile":
                verified_user,
            "verified":
                True,
        }

    # ════════════════════════════════════════════════════════════════
    # Thread Helper
    # ════════════════════════════════════════════════════════════════

    async def _run_in_thread(
        self,
        func,
        *args,
        **kwargs,
    ):
        """
        Async-safe blocking wrapper.
        """

        import asyncio

        return await asyncio.to_thread(
            func,
            *args,
            **kwargs,
        )

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate Google OAuth infrastructure.
        """

        try:

            configured = all(
                [
                    self.client_id,
                    self.client_secret,
                    self.redirect_uri,
                ]
            )

            return {
                "healthy":
                    configured,
                "oauth":
                    (
                        "operational"
                        if configured
                        else "misconfigured"
                    ),
                "provider":
                    "google",
            }

        except Exception as e:

            logger.error(
                f"""
                OAuth health check failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "oauth": "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Instance
# ════════════════════════════════════════════════════════════════════

google_oauth = (
    GoogleOAuthHandler()
)