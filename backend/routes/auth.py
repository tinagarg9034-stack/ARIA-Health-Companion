from __future__ import annotations
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status,
)
from core.logger import logger
from pydantic import BaseModel, EmailStr, Field

from auth.auth_service import (
    AuthService,
    GoogleLoginRequest,
    LoginRequest,
    RegisterRequest,
    auth_service,
)


# ════════════════════════════════════════════════════════════════════
# Router
# ════════════════════════════════════════════════════════════════════

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)
security = HTTPBearer()  # For token extraction in dependencies


# ════════════════════════════════════════════════════════════════════
# Request / Response Models
# ════════════════════════════════════════════════════════════════════

class RefreshTokenRequest(
    BaseModel
):
    refresh_token: str


class ChangePasswordRequest(
    BaseModel
):
    current_password: str

    new_password: str = Field(
        min_length=8,
        max_length=128,
    )


class ProfileUpdateRequest(
    BaseModel
):
    full_name: Optional[str] = None

    phone_number: Optional[
        str
    ] = None

    language_preference: Optional[
        str
    ] = None

    timezone: Optional[
        str
    ] = None

    profile_image: Optional[
        str
    ] = None


class AuthResponse(
    BaseModel
):
    success: bool

    message: str

    data: Optional[
        Dict[str, Any]
    ] = None

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )


# ════════════════════════════════════════════════════════════════════
# Authentication Dependency
# ════════════════════════════════════════════════════════════════════

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        security
    ),
):
    """
    Retrieve authenticated user.
    """

    try:

        token = credentials.credentials

        user = (
            await auth_service
            .get_current_user(
                token
            )
        )

        return user

    except Exception:

        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )


# ════════════════════════════════════════════════════════════════════
# Register
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/register",
    response_model=AuthResponse,
)
async def register_user(
    payload: RegisterRequest,
):
    """
    User registration endpoint.
    """

    try:

        result = (
            await auth_service
            .register_user(
                payload
            )
        )

        return AuthResponse(
            success=True,
            message=(
                "Registration successful"
            ),
            data=result,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Registration failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Registration failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Login
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/login",
    response_model=AuthResponse,
)
async def login_user(
    payload: LoginRequest,
):
    """
    Secure user login.
    """

    try:

        result = (
            await auth_service
            .login_user(
                payload
            )
        )

        return AuthResponse(
            success=True,
            message=(
                "Login successful"
            ),
            data=result,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Login failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail="Login failed",
        )


# ════════════════════════════════════════════════════════════════════
# Google OAuth
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/google",
    response_model=AuthResponse,
)
async def google_login(
    payload:
    GoogleLoginRequest,
):
    """
    Continue with Google endpoint.
    """

    try:

        result = (
            await auth_service
            .google_login(
                payload
            )
        )

        return AuthResponse(
            success=True,
            message=(
                "Google login successful"
            ),
            data=result,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Google login failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Google authentication failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Refresh Token
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/refresh",
    response_model=AuthResponse,
)
async def refresh_token(
    payload:
    RefreshTokenRequest,
):
    """
    Refresh JWT session token.
    """

    try:

        token_payload = (
            await auth_service
            .verify_token(
                payload
                .refresh_token
            )
        )

        if (
            token_payload.get(
                "type"
            )
            != "refresh"
        ):

            raise HTTPException(
                status_code=401,
                detail=(
                    "Invalid refresh token"
                ),
            )

        access_token = (
            await auth_service
            .create_access_token(
                {
                    "sub":
                        token_payload[
                            "sub"
                        ]
                }
            )
        )

        return AuthResponse(
            success=True,
            message=(
                "Token refreshed"
            ),
            data={
                "access_token":
                    access_token
            },
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Token refresh failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Token refresh failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Logout
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/logout",
    response_model=AuthResponse,
)
async def logout_user(
    request: Request,
):
    """
    Secure logout endpoint.
    """

    try:

        auth_header = (
            request.headers.get(
                "Authorization"
            )
        )

        if not auth_header:

            raise HTTPException(
                status_code=401,
                detail=(
                    "Missing token"
                ),
            )

        token = auth_header.replace(
            "Bearer ",
            ""
        )

        result = (
            await auth_service
            .logout_user(
                token
            )
        )

        return AuthResponse(
            success=True,
            message=(
                "Logout successful"
            ),
            data=result,
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Logout failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail="Logout failed",
        )


# ════════════════════════════════════════════════════════════════════
# Current User
# ════════════════════════════════════════════════════════════════════

@router.get(
    "/me",
    response_model=AuthResponse,
)
async def get_me(
    current_user=Depends(
        get_current_user
    ),
):
    """
    Authenticated user profile.
    """

    return AuthResponse(
        success=True,
        message=(
            "Authenticated user"
        ),
        data={
            "user": current_user
        },
    )


# ════════════════════════════════════════════════════════════════════
# Update Profile
# ════════════════════════════════════════════════════════════════════

@router.put(
    "/profile",
    response_model=AuthResponse,
)
async def update_profile(
    payload:
    ProfileUpdateRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Update user profile.
    """

    try:

        update_data = (
            payload.model_dump(
                exclude_none=True
            )
        )

        if not update_data:

            raise HTTPException(
                status_code=400,
                detail=(
                    "No update data provided"
                ),
            )

        result = (
            auth_service
            .supabase.table(
                "users"
            )
            .update(
                update_data
            )
            .eq(
                "id",
                current_user["id"],
            )
            .execute()
        )

        return AuthResponse(
            success=True,
            message=(
                "Profile updated successfully"
            ),
            data={
                "user":
                    result.data[0]
            },
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            f"""
            Profile update failed
            error={str(e)}
            """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Profile update failed"
            ),
        )


# ════════════════════════════════════════════════════════════════════
# Change Password
# ════════════════════════════════════════════════════════════════════

@router.post(
    "/change-password",
    response_model=AuthResponse,
)
async def change_password(
    payload:
    ChangePasswordRequest,
    current_user=Depends(
        get_current_user
    ),
):
    """
    Secure password update.
    """

    db_user = (
        await auth_service.get_user_by_email(
            current_user["email"]
        )
    )

    if not db_user:

        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    if not db_user.get(
        "hashed_password"
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Password login unavailable "
                "for OAuth accounts"
            ),
        )

    valid_password = (
        await auth_service
        .verify_password(
            payload
            .current_password,
            db_user[
                "hashed_password"
            ],
        )
    )

    if not valid_password:

        raise HTTPException(
            status_code=401,
            detail=(
                "Current password incorrect"
            ),
        )

    try:
        new_hashed_password = (
            await auth_service
            .hash_password(
                payload
                .new_password
            )
        )

        auth_service.supabase.table(
            "users"
        ).update(
            {
                "hashed_password":
                    new_hashed_password
            }
        ).eq(
            "id",
            current_user["id"],
        ).execute()

        return AuthResponse(
            success=True,
            message=(
                "Password updated successfully"
            ),
        )
    except Exception as e:
        logger.error(
            f"""
        Password change failed
        error={str(e)}
        """
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Password update failed"
            ),
        )