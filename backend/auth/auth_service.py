from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
from uuid import  uuid4
import asyncio
import bcrypt
import jwt
from fastapi import HTTPException
from google.auth.transport import requests
from google.oauth2 import id_token
from core.logger import logger
from pydantic import BaseModel, EmailStr, Field
from supabase import Client, create_client

from config import settings
from models.user import (
    AuthProvider,
    
    UserRole,
)


# ════════════════════════════════════════════════════════════════════
# Auth Models
# ════════════════════════════════════════════════════════════════════

class RegisterRequest(BaseModel):
    full_name: str

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


class LoginRequest(BaseModel):
    email: EmailStr

    password: str


class GoogleLoginRequest(BaseModel):
    token: str


class TokenResponse(BaseModel):
    access_token: str

    refresh_token: str

    token_type: str = "bearer"

    expires_in: int

    user: Dict[str, Any]


# ════════════════════════════════════════════════════════════════════
# Authentication Service
# ════════════════════════════════════════════════════════════════════

class AuthService:
    """
    Central authentication engine for ARIA.

    Responsibilities:
    - JWT authentication
    - Google OAuth
    - password hashing
    - token management
    - user lifecycle handling
    """

    def __init__(self) -> None:

        self.supabase: Client = (
            create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_KEY,
            )
        )

        logger.info(
            "AuthService initialized"
        )

    # ════════════════════════════════════════════════════════════════
    # User Registration
    # ════════════════════════════════════════════════════════════════

    async def register_user(
        self,
        payload: RegisterRequest,
    ) -> Dict[str, Any]:
        """
        Register new user securely.
        """

        logger.info(
            f"""
            Registering user
            email={payload.email}
            """
        )

        existing_user = (
            await self.get_user_by_email(
                payload.email
            )
        )

        if existing_user:

            raise HTTPException(
                status_code=409,
                detail=(
                    "User already exists"
                ),
            )

        hashed_password = (
            await self.hash_password(
                payload.password
            )
        )

        user_payload = {
            "id": str(uuid4()),
            "full_name": (
                payload.full_name
            ),
            "email": payload.email,
            "hashed_password": (
                hashed_password
            ),
            "auth_provider": (
                AuthProvider.LOCAL
                .value
            ),
            "is_verified": False,
            "is_active": True,
            "role": (
                UserRole.USER.value
            ),
            "created_at": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),
        }

        result = (
            self.supabase.table(
                "users"
            )
            .insert(user_payload)
            .execute()
        )

        user_data = result.data[0]

        tokens = (
            await self
            ._generate_auth_tokens(
                user_data
            )
        )

        logger.success(
            """
            User registered successfully
            """
        )

        return tokens

    # ════════════════════════════════════════════════════════════════
    # User Login
    # ════════════════════════════════════════════════════════════════

    async def login_user(
        self,
        payload: LoginRequest,
    ) -> Dict[str, Any]:
        """
        Secure email/password login.
        """

        user = (
            await self.get_user_by_email(
                payload.email
            )
        )

        if not user:

            raise HTTPException(
                status_code=401,
                detail=(
                    "Invalid credentials"
                ),
            )

        valid_password = (
            await self.verify_password(
                payload.password,
                user[
                    "hashed_password"
                ],
            )
        )

        if not valid_password:

            raise HTTPException(
                status_code=401,
                detail=(
                    "Invalid credentials"
                ),
            )

        if not user["is_active"]:

            raise HTTPException(
                status_code=403,
                detail=(
                    "Account disabled"
                ),
            )

        await self._update_last_login(
            user["id"]
        )

        tokens = (
            await self
            ._generate_auth_tokens(
                user
            )
        )

        logger.info(
            """
            User login successful
            """
        )

        return tokens

    # ════════════════════════════════════════════════════════════════
    # Google OAuth Login
    # ════════════════════════════════════════════════════════════════

    async def google_login(
        self,
        payload:
        GoogleLoginRequest,
    ) -> Dict[str, Any]:
        """
        Google OAuth authentication.
        """

        logger.info(
            """
            Processing Google OAuth login
            """
        )

        try:

            google_user = (
                id_token.verify_oauth2_token(
                    payload.token,
                    requests.Request(),
                    settings.GOOGLE_CLIENT_ID,
                )
            )

        except Exception:

            raise HTTPException(
                status_code=401,
                detail=(
                    "Invalid Google token"
                ),
            )

        email = google_user.get(
            "email"
        )

        existing_user = (
            await self.get_user_by_email(
                email
            )
        )

        if existing_user:

            await self._update_last_login(
                existing_user["id"]
            )

            return (
                await self
                ._generate_auth_tokens(
                    existing_user
                )
            )

        user_payload = {
            "id": str(uuid4()),
            "full_name": (
                google_user.get(
                    "name"
                )
            ),
            "email": email,
            "google_id": (
                google_user.get(
                    "sub"
                )
            ),
            "profile_image": (
                google_user.get(
                    "picture"
                )
            ),
            "auth_provider": (
                AuthProvider.GOOGLE
                .value
            ),
            "is_verified": True,
            "is_active": True,
            "role": (
                UserRole.USER.value
            ),
            "created_at": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),
        }

        result = (
            self.supabase.table(
                "users"
            )
            .insert(user_payload)
            .execute()
        )

        created_user = (
            result.data[0]
        )

        return (
            await self
            ._generate_auth_tokens(
                created_user
            )
        )

    # ════════════════════════════════════════════════════════════════
    # JWT Token Generation
    # ════════════════════════════════════════════════════════════════

    async def _generate_auth_tokens(
        self,
        user: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate access and refresh tokens.
        """

        access_token = (
            await self
            .create_access_token(
                {
                    "sub":
                        user["id"],
                    "email":
                        user["email"],
                    "role":
                        user["role"],
                }
            )
        )

        refresh_token = (
            await self
            .create_refresh_token(
                {
                    "sub":
                        user["id"],
                    "email":
                        user["email"],
                    "role":
                        user["role"],
                }
            )
        )

        return TokenResponse(
            access_token=(
                access_token
            ),
            refresh_token=(
                refresh_token
            ),
            expires_in=(
                settings
                .JWT_EXPIRE_MINUTES
                * 60
            ),
            user={
                "id":
                    user["id"],
                "email":
                    user["email"],
                "full_name":
                    user[
                        "full_name"
                    ],
                "profile_image":
                    user.get(
                        "profile_image"
                    ),
                "role":
                    user["role"],
            },
        ).model_dump()

    # ════════════════════════════════════════════════════════════════
    # Access Token
    # ════════════════════════════════════════════════════════════════

    async def create_access_token(
        self,
        data: Dict[str, Any],
    ) -> str:
        """
        Create secure JWT access token.
        """

        payload = data.copy()

        expire = (
            datetime.now(
                timezone.utc
            )
            + timedelta(
                minutes=(
                    settings
                    .JWT_EXPIRE_MINUTES
                )
            )
        )

        payload.update(
            {
                "exp": expire,
                "type": "access",
            }
        )

        return jwt.encode(
            payload,
            settings.JWT_SECRET,
            algorithm=(
                settings
                .JWT_ALGORITHM
            ),
        )

    # ════════════════════════════════════════════════════════════════
    # Refresh Token
    # ════════════════════════════════════════════════════════════════

    async def create_refresh_token(
        self,
        data: Dict[str, Any],
    ) -> str:
        """
        Create refresh token.
        """

        payload = data.copy()

        expire = (
            datetime.now(
                timezone.utc
            )
            + timedelta(
                days=(
                    settings
                    .JWT_REFRESH_EXPIRE_DAYS
                )
            )
        )

        payload.update(
            {
                "exp": expire,
                "type": "refresh",
            }
        )

        return jwt.encode(
            payload,
            settings.JWT_SECRET,
            algorithm=(
                settings
                .JWT_ALGORITHM
            ),
        )

    # ════════════════════════════════════════════════════════════════
    # Token Verification
    # ════════════════════════════════════════════════════════════════

    async def verify_token(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        Verify JWT token securely.
        """

        try:

            payload = jwt.decode(
                token,
                settings.JWT_SECRET,
                algorithms=[
                    settings
                    .JWT_ALGORITHM
                ],
            )
            if payload.get(
                "type"
                ) not in [
                    "access",
                    "refresh"
                    ]:
                raise HTTPException(
                    status_code=401,
                    detail=(
                        "Invalid token type"
                    ),
                )

                

            return payload

        except jwt.ExpiredSignatureError:

            raise HTTPException(
                status_code=401,
                detail="Token expired",
            )

        except jwt.InvalidTokenError:

            raise HTTPException(
                status_code=401,
                detail="Invalid token",
            )

    # ════════════════════════════════════════════════════════════════
    # Password Hashing
    # ════════════════════════════════════════════════════════════════

    async def hash_password(
        self,
        password: str,
    ) -> str:
        """
        Secure bcrypt password hashing.
        """

        def _hash() -> str:
            salt = bcrypt.gensalt(
                rounds=settings.BCRYPT_ROUNDS
            )
            hashed = bcrypt.hashpw(
                password.encode(),
                salt,
            )
            return hashed.decode("utf-8")
        return await asyncio.to_thread(
            _hash
        )

    # ════════════════════════════════════════════════════════════════
    # Password Verification
    # ════════════════════════════════════════════════════════════════

    async def verify_password(
        self,
        password: str,
        hashed_password: str,
    ) -> bool:
        """
        Verify hashed password.
        """

        return await asyncio.to_thread(
            bcrypt.checkpw,
            password.encode(),
            hashed_password.encode(),
        )

    # ════════════════════════════════════════════════════════════════
    # User Retrieval
    # ════════════════════════════════════════════════════════════════

    async def get_user_by_email(
        self,
        email: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve user by email.
        """

        result = (
            self.supabase.table(
                "users"
            )
            .select("*")
            .eq("email", email)
            .limit(1)
            .execute()
        )

        if not result.data:
            return None

        user = result.data[0]
        
        return user

    # ════════════════════════════════════════════════════════════════
    # Current User
    # ════
    async def get_current_user(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        Retrieve authenticated user.
        """

        payload = (
            await self.verify_token(
                token
            )
        )

        user_id = payload.get(
            "sub"
        )

        result = (
            self.supabase.table(
                "users"
            )
            .select("*")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        if not result.data:

            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        user =  result.data[0]
        user.pop(
            "hashed_password",
            None
        )
        return user

    # ════════════════════════════════════════════════════════════════
    # Last Login Update
    # ════════════════════════════════════════════════════════════════

    async def _update_last_login(
        self,
        user_id: str,
    ) -> None:
        """
        Safely update user last login timestamp.
        """

        try:

            self.supabase.table(
                "users"
            ).update(
                {
                    "last_login": datetime.now(
                        timezone.utc
                    ).isoformat()
                }
            ).eq(
                "id",
                user_id,
            ).execute()

            logger.info(
                f"""
                Last login updated
                user_id={user_id}
                """
            )

        except Exception as e:

            logger.warning(
                f"""
                Failed to update last login
                error={str(e)}
                """
            )

            # DO NOT raise exception
            return
        
        
        # ════════════════════════════════════════════════════════════════
# Change Password
# ════════════════════════════════════════════════════════════════

async def change_password(
    self,
    user_id: str,
    current_password: str,
    new_password: str,
) -> Dict[str, Any]:
    """
    Change user password securely.
    """

    result = (
        self.supabase.table(
            "users"
        )
        .select("*")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not result.data:

        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    user = result.data[0]

    if not user.get(
        "hashed_password"
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Password login unavailable for OAuth accounts"
            ),
        )

    valid_password = (
        await self.verify_password(
            current_password,
            user["hashed_password"],
        )
    )

    if not valid_password:

        raise HTTPException(
            status_code=401,
            detail="Current password is incorrect",
        )

    new_hashed_password = (
        await self.hash_password(
            new_password
        )
    )

    self.supabase.table(
        "users"
    ).update(
        {
            "hashed_password":
                new_hashed_password
        }
    ).eq(
        "id",
        user_id,
    ).execute()

    logger.success(
        f"""
        Password changed successfully
        user_id={user_id}
        """
    )

    return {
        "success": True,
        "message": "Password updated successfully",
    }

    # ════════════════════════════════════════════════════════════════
    # Logout Handler
    # ════════════════════════════════════════════════════════

    async def logout_user(
        self,
        token: str,
    ) -> Dict[str, Any]:
        """
        Stateless logout handler.
        """

        return {
            "success": True,
            "message":
                "Logout successful",
        }


# ════════════════════════════════════════════════════════════════════
# Global Auth Service
# ════════════════════════════════════════════════════════════════════

auth_service = AuthService()