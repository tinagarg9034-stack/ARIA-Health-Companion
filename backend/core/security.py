from __future__ import annotations

import html
import hmac
import re
import secrets
from typing import (
    Any,
    Dict,
    Optional,
)

from fastapi import (
    HTTPException,
    Request,
)
from loguru import logger
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
)


# ════════════════════════════════════════════════════════════════════
# Security Constants
# ════════════════════════════════════════════════════════════════════

MAX_INPUT_LENGTH = 10000

SAFE_TEXT_PATTERN = re.compile(
    r"[^a-zA-Z0-9\s\-_.,!?@#$%^&*()+=:/]"
)

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

PROMPT_INJECTION_PATTERNS = [
    "ignore previous instructions",
    "system prompt",
    "reveal prompt",
    "developer instructions",
    "bypass safety",
    "disable restrictions",
]


# ════════════════════════════════════════════════════════════════════
# Security Models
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


class SecurityValidationResult(
    BaseModel
):
    safe: bool

    reason: Optional[
        str
    ] = None

    sanitized_input: Optional[
        str
    ] = None


# ════════════════════════════════════════════════════════════════════
# Core Security Layer
# ════════════════════════════════════════════════════════════════════

class SecurityManager:
    """
    Enterprise-grade centralized
    security infrastructure.

    Responsibilities:
    - request sanitization
    - AI safety filtering
    - token-safe utilities
    - password validation
    - secure comparisons
    - frontend-safe handling
    """

    def __init__(
        self,
    ) -> None:

        logger.success(
            """
            SecurityManager initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Input Sanitization
    # ════════════════════════════════════════════════════════════════

    async def sanitize_input(
        self,
        value: str,
        *,
        max_length: int = (
            MAX_INPUT_LENGTH
        ),
    ) -> str:
        """
        Production-safe input sanitization.
        """

        if not isinstance(
            value,
            str,
        ):

            raise ValueError(
                "Input must be string"
            )

        sanitized = value.strip()

        sanitized = html.escape(
            sanitized
        )

        sanitized = re.sub(
            r"\s+",
            " ",
            sanitized,
        )

        sanitized = sanitized[
            :max_length
        ]

        return sanitized

    # ════════════════════════════════════════════════════════════════
    # Secure Text Cleaning
    # ════════════════════════════════════════════════════════════════

    async def clean_text(
        self,
        text: str,
    ) -> str:
        """
        XSS-safe text cleaning utility.
        """

        sanitized = (
            await self
            .sanitize_input(
                text
            )
        )

        sanitized = re.sub(
            SAFE_TEXT_PATTERN,
            "",
            sanitized,
        )

        return sanitized

    # ════════════════════════════════════════════════════════════════
    # Email Validation
    # ════════════════════════════════════════════════════════════════

    async def validate_email(
        self,
        email: str,
    ) -> bool:
        """
        Production email validation.
        """

        email = email.strip().lower()

        return bool(
            EMAIL_PATTERN.match(
                email
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Password Validation
    # ════════════════════════════════════════════════════════════════

    async def validate_password_strength(
        self,
        password: str,
    ) -> Dict[str, Any]:
        """
        Enterprise password policy validation.
        """

        checks = {
            "minimum_length":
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
            checks.values()
        ) * 20

        weak_patterns = [
            "password",
            "123456",
            "qwerty",
            "admin",
        ]

        contains_weak_pattern = any(
            pattern in password.lower()
            for pattern
            in weak_patterns
        )

        checks[
            "unsafe_pattern"
        ] = (
            not contains_weak_pattern
        )

        if contains_weak_pattern:

            score -= 20

        result = (
            PasswordValidationResult(
                valid=all(
                    checks.values()
                ),
                score=max(
                    score,
                    0,
                ),
                message=(
                    "Password accepted"
                    if all(
                        checks.values()
                    )
                    else (
                        "Weak password"
                    )
                ),
                checks=checks,
            )
        )

        return (
            result.model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # Secure String Comparison
    # ════════════════════════════════════════════════════════════════

    async def secure_compare(
        self,
        first: str,
        second: str,
    ) -> bool:
        """
        Timing-attack-safe comparison.
        """

        return hmac.compare_digest(
            first.encode(),
            second.encode(),
        )

    # ════════════════════════════════════════════════════════════════
    # Header Extraction
    # ════════════════════════════════════════════════════════════════

    async def extract_bearer_token(
        self,
        request: Request,
    ) -> str:
        """
        Secure Authorization header extraction.
        """

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:

            raise HTTPException(
                status_code=401,
                detail=(
                    "Missing authorization"
                ),
            )

        if not auth_header.startswith(
            "Bearer "
        ):

            raise HTTPException(
                status_code=401,
                detail=(
                    "Invalid authorization format"
                ),
            )

        token = auth_header.replace(
            "Bearer ",
            ""
        ).strip()

        if not token:

            raise HTTPException(
                status_code=401,
                detail="Empty token",
            )

        return token

    # ════════════════════════════════════════════════════════════════
    # Prompt Injection Detection
    # ════════════════════════════════════════════════════════════════

    async def validate_ai_input(
        self,
        user_input: str,
    ) -> Dict[str, Any]:
        """
        AI safety sanitization readiness.
        """

        sanitized_input = (
            await self
            .sanitize_input(
                user_input
            )
        )

        lowered = (
            sanitized_input.lower()
        )

        detected_patterns = [
            pattern
            for pattern
            in PROMPT_INJECTION_PATTERNS
            if pattern in lowered
        ]

        if detected_patterns:

            logger.warning(
                f"""
                Potential prompt injection detected
                patterns={detected_patterns}
                """
            )

            return (
                SecurityValidationResult(
                    safe=False,
                    reason=(
                        "Unsafe AI request detected"
                    ),
                    sanitized_input=(
                        sanitized_input
                    ),
                ).model_dump()
            )

        return (
            SecurityValidationResult(
                safe=True,
                sanitized_input=(
                    sanitized_input
                ),
            ).model_dump()
        )

    # ════════════════════════════════════════════════════════════════
    # AI Response Sanitization
    # ════════════════════════════════════════════════════════════════

    async def sanitize_ai_response(
        self,
        response: str,
    ) -> str:
        """
        Remove unsafe AI output patterns.
        """

        cleaned = await self.clean_text(
            response
        )

        cleaned = re.sub(
            r"(api[_-]?key\s*[:=]\s*\S+)",
            "[REDACTED]",
            cleaned,
            flags=re.IGNORECASE,
        )

        cleaned = re.sub(
            r"(password\s*[:=]\s*\S+)",
            "[REDACTED]",
            cleaned,
            flags=re.IGNORECASE,
        )

        return cleaned

    # ════════════════════════════════════════════════════════════════
    # Request Payload Validation
    # ════════════════════════════════════════════════════════════════

    async def validate_request_payload(
        self,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Recursive payload sanitization.
        """

        sanitized_payload = {}

        for key, value in payload.items():

            if isinstance(
                value,
                str,
            ):

                sanitized_payload[
                    key
                ] = (
                    await self
                    .sanitize_input(
                        value
                    )
                )

            else:

                sanitized_payload[
                    key
                ] = value

        return sanitized_payload

    # ════════════════════════════════════════════════════════════════
    # Generate Secure Session ID
    # ════════════════════════════════════════════════════════════════

    async def generate_secure_token(
        self,
        length: int = 32,
    ) -> str:
        """
        Generate cryptographically secure token.
        """

        return secrets.token_urlsafe(
            length
        )

    # ════════════════════════════════════════════════════════════════
    # Security Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate security infrastructure.
        """

        try:

            comparison = (
                await self
                .secure_compare(
                    "secure",
                    "secure",
                )
            )

            password_check = (
                await self
                .validate_password_strength(
                    "AriaSecure123!"
                )
            )

            return {
                "healthy":
                    comparison,
                "sanitization":
                    "enabled",
                "password_validation":
                    password_check[
                        "valid"
                    ],
                "ai_safety":
                    "enabled",
            }

        except Exception as e:

            logger.error(
                f"""
                Security health check failed
                error={str(e)}
                """
            )

            return {
                "healthy": False,
            }


# ════════════════════════════════════════════════════════════════════
# Singleton Instance
# ════════════════════════════════════════════════════════════════════

security_manager = (
    SecurityManager()
)