from __future__ import annotations

import re
from typing import Dict

from loguru import logger
from passlib.context import CryptContext
from pydantic import BaseModel, Field


# ════════════════════════════════════════════════════════════════════
# Password Security Configuration
# ════════════════════════════════════════════════════════════════════

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,
)


# ════════════════════════════════════════════════════════════════════
# Password Validation Models
# ════════════════════════════════════════════════════════════════════

class PasswordValidationResult(
    BaseModel
):
    valid: bool

    score: int = Field(
        ge=0,
        le=100,
    )

    message: str

    checks: Dict[str, bool]


# ════════════════════════════════════════════════════════════════════
# Password Security Handler
# ════════════════════════════════════════════════════════════════════

class PasswordHandler:
    """
    Enterprise-grade password security
    infrastructure for ARIA.

    Responsibilities:
    - bcrypt hashing
    - secure verification
    - password strength validation
    - credential protection
    """

    def __init__(
        self,
    ) -> None:

        logger.success(
            """
            PasswordHandler initialized
            """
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

        try:

            sanitized_password = (
                self
                .sanitize_password(
                    password
                )
            )

            hashed_password = (
                pwd_context.hash(
                    sanitized_password
                )
            )

            return hashed_password

        except Exception as e:

            logger.exception(
                f"""
                Password hashing failed
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Password hashing failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Password Verification
    # ════════════════════════════════════════════════════════════════

    async def verify_password(
        self,
        plain_password: str,
        hashed_password: str,
    ) -> bool:
        """
        Timing-safe password verification.
        """

        try:

            sanitized_password = (
                self
                .sanitize_password(
                    plain_password
                )
            )

            return pwd_context.verify(
                sanitized_password,
                hashed_password,
            )

        except Exception as e:

            logger.warning(
                f"""
                Password verification failed
                error={str(e)}
                """
            )

            return False

    # ════════════════════════════════════════════════════════════════
    # Password Strength Validation
    # ════════════════════════════════════════════════════════════════

    async def validate_password_strength(
        self,
        password: str,
    ) -> Dict[str, object]:
        """
        Production-grade password policy validation.
        """

        password = (
            self
            .sanitize_password(
                password
            )
        )

        checks = {
            "min_length":
                len(password) >= 8,

            "uppercase":
                bool(
                    re.search(
                        r"[A-Z]",
                        password,
                    )
                ),

            "lowercase":
                bool(
                    re.search(
                        r"[a-z]",
                        password,
                    )
                ),

            "number":
                bool(
                    re.search(
                        r"\d",
                        password,
                    )
                ),

            "special_character":
                bool(
                    re.search(
                        r"[!@#$%^&*(),.?\":{}|<>]",
                        password,
                    )
                ),
        }

        score = sum(
            value is True
            for value in checks.values()
        ) * 20

        unsafe_patterns = [
            "password",
            "123456",
            "qwerty",
            "admin",
            "welcome",
        ]

        unsafe_detected = any(
            pattern in password.lower()
            for pattern
            in unsafe_patterns
        )

        if unsafe_detected:

            checks[
                "unsafe_pattern"
            ] = False

            score -= 20

        else:

            checks[
                "unsafe_pattern"
            ] = True

        is_valid = all(
            checks.values()
        )

        validation_result = (
            PasswordValidationResult(
                valid=is_valid,
                score=max(
                    score,
                    0,
                ),
                message=(
                    "Strong password"
                    if is_valid
                    else (
                        "Password does not "
                        "meet security "
                        "requirements"
                    )
                ),
                checks=checks,
            )
        )

        return (
            validation_result
            .model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # Password Sanitization
    # ════════════════════════════════════════════════════════════════

    def sanitize_password(
        self,
        password: str,
    ) -> str:
        """
        Sanitize incoming password safely.
        """

        if not isinstance(
            password,
            str,
        ):

            raise ValueError(
                "Password must be string"
            )

        sanitized = (
            password.strip()
        )

        if not sanitized:

            raise ValueError(
                "Password cannot be empty"
            )

        return sanitized

    # ════════════════════════════════════════════════════════════════
    # Secure Password Policy Check
    # ════════════════════════════════════════════════════════════════

    async def enforce_password_policy(
        self,
        password: str,
    ) -> None:
        """
        Enforce mandatory password policy.
        """

        validation = (
            await self
            .validate_password_strength(
                password
            )
        )

        if not validation[
            "valid"
        ]:

            logger.warning(
                """
                Weak password rejected
                """
            )

            raise ValueError(
                validation[
                    "message"
                ]
            )

    # ════════════════════════════════════════════════════════════════
    # Password Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, object]:
        """
        Validate password infrastructure.
        """

        try:

            test_password = (
                "AriaSecure123!"
            )

            hashed = (
                await self
                .hash_password(
                    test_password
                )
            )

            verified = (
                await self
                .verify_password(
                    test_password,
                    hashed,
                )
            )

            return {
                "healthy":
                    verified,
                "bcrypt":
                    "operational",
                "security":
                    "enabled",
            }

        except Exception as e:

            logger.error(
                f"""
                Password health check failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
                "bcrypt": "offline",
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Instance
# ════════════════════════════════════════════════════════════════════

password_handler = PasswordHandler()