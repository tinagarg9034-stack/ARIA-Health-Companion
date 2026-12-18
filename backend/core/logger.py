from __future__ import annotations

import json
import logging
import re
import sys
import traceback
from contextvars import ContextVar
from pathlib import Path
from typing import (
    Any,
    Dict,
    Optional,
)

from loguru import logger

from config import settings


# ════════════════════════════════════════════════════════════════════
# Request Correlation Context
# ════════════════════════════════════════════════════════════════════

request_id_context: ContextVar[
    Optional[str]
] = ContextVar(
    "request_id",
    default=None,
)


# ════════════════════════════════════════════════════════════════════
# Sensitive Data Filters
# ════════════════════════════════════════════════════════════════════

SENSITIVE_PATTERNS = [
    r"Bearer\s+[A-Za-z0-9\-._~+/]+=*",
    r"api[_-]?key\s*[:=]\s*\S+",
    r"password\s*[:=]\s*\S+",
    r"jwt\s*[:=]\s*\S+",
    r"token\s*[:=]\s*\S+",
    r"secret\s*[:=]\s*\S+",
]


# ════════════════════════════════════════════════════════════════════
# Log Directories
# ════════════════════════════════════════════════════════════════════

LOG_DIR = Path("logs")

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ════════════════════════════════════════════════════════════════════
# Logger Manager
# ════════════════════════════════════════════════════════════════════

class LoggerManager:
    """
    Enterprise-grade centralized
    logging infrastructure.

    Responsibilities:
    - structured JSON logging
    - request tracing
    - AI workflow logging
    - security-safe logging
    - observability infrastructure
    """

    def __init__(
        self,
    ) -> None:

        self.environment = (
            settings.ENVIRONMENT
        )

        self.log_level = (
            settings.LOG_LEVEL
        )

        self._configure_logger()

        logger.success(
            """
            Central logger initialized
            """
        )

    # ════════════════════════════════════════════════════════════════
    # Logger Configuration
    # ════════════════════════════════════════════════════════════════

    def _configure_logger(
        self,
    ) -> None:
        """
        Configure production-safe logger.
        """

        logger.remove()

        # Development Console Logs
        logger.add(
            sys.stdout,
            level=self.log_level,
            colorize=(
                self.environment
                != "production"
            ),
            enqueue=True,
            backtrace=False,
            diagnose=False,
            format=(
                "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:"
                "<cyan>{function}</cyan>:"
                "<cyan>{line}</cyan> | "
                "{message}"
            ),
            filter=self._sanitize_filter,
        )

        # Structured JSON Logs
        logger.add(
            LOG_DIR / "app.json",
            rotation="20 MB",
            retention="30 days",
            compression="zip",
            serialize=True,
            enqueue=True,
            backtrace=False,
            diagnose=False,
            level=self.log_level,
            filter=self._sanitize_filter,
        )

        # Error Logs
        logger.add(
            LOG_DIR / "errors.log",
            rotation="10 MB",
            retention="60 days",
            compression="zip",
            enqueue=True,
            level="ERROR",
            backtrace=True,
            diagnose=False,
            format=(
                "{time} | "
                "{level} | "
                "{message}"
            ),
            filter=self._sanitize_filter,
        )

    # ════════════════════════════════════════════════════════════════
    # Sensitive Data Sanitizer
    # ════════════════════════════════════════════════════════════════

    def sanitize_log_data(
        self,
        value: str,
    ) -> str:
        """
        Remove sensitive data from logs.
        """

        sanitized = value

        for pattern in (
            SENSITIVE_PATTERNS
        ):

            sanitized = re.sub(
                pattern,
                "[REDACTED]",
                sanitized,
                flags=re.IGNORECASE,
            )

        return sanitized

    # ════════════════════════════════════════════════════════════════
    # Internal Log Filter
    # ════════════════════════════════════════════════════════════════

    def _sanitize_filter(
        self,
        record: Dict[str, Any],
    ) -> bool:
        """
        Sanitize structured log records.
        """

        message = str(
            record.get(
                "message",
                "",
            )
        )

        record["message"] = (
            self
            .sanitize_log_data(
                message
            )
        )

        return True

    # ════════════════════════════════════════════════════════════════
    # Request Correlation
    # ════════════════════════════════════════════════════════════════

    async def set_request_id(
        self,
        request_id: str,
    ) -> None:
        """
        Attach request correlation ID.
        """

        request_id_context.set(
            request_id
        )

    async def get_request_id(
        self,
    ) -> Optional[str]:
        """
        Retrieve request correlation ID.
        """

        return (
            request_id_context.get()
        )

    # ════════════════════════════════════════════════════════════════
    # Structured API Logging
    # ════════════════════════════════════════════════════════════════

    async def log_api_request(
        self,
        *,
        method: str,
        endpoint: str,
        user_id: Optional[
            str
        ] = None,
        status_code: Optional[
            int
        ] = None,
        duration_ms: Optional[
            float
        ] = None,
    ) -> None:
        """
        Structured FastAPI request logging.
        """

        payload = {
            "type":
                "api_request",
            "method":
                method,
            "endpoint":
                endpoint,
            "user_id":
                user_id,
            "status_code":
                status_code,
            "duration_ms":
                duration_ms,
            "request_id":
                request_id_context
                .get(),
        }

        logger.bind(
            category="api"
        ).info(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # AI Workflow Logging
    # ════════════════════════════════════════════════════════════════

    async def log_ai_event(
        self,
        *,
        agent: str,
        event: str,
        metadata:
        Optional[
            Dict[str, Any]
        ] = None,
    ) -> None:
        """
        AI orchestration logging.
        """

        payload = {
            "type":
                "ai_event",
            "agent":
                agent,
            "event":
                event,
            "metadata":
                metadata or {},
            "request_id":
                request_id_context
                .get(),
        }

        logger.bind(
            category="ai"
        ).info(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # WebSocket Logging
    # ════════════════════════════════════════════════════════════════

    async def log_websocket_event(
        self,
        *,
        session_id: str,
        event: str,
    ) -> None:
        """
        WebSocket event logging.
        """

        payload = {
            "type":
                "websocket",
            "session_id":
                session_id,
            "event":
                event,
            "request_id":
                request_id_context
                .get(),
        }

        logger.bind(
            category="websocket"
        ).info(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Authentication Logging
    # ════════════════════════════════════════════════════════════════

    async def log_auth_event(
        self,
        *,
        event: str,
        email: Optional[
            str
        ] = None,
        success: bool = True,
    ) -> None:
        """
        Secure authentication logging.
        """

        payload = {
            "type":
                "auth_event",
            "event":
                event,
            "email":
                email,
            "success":
                success,
        }

        logger.bind(
            category="auth"
        ).info(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Emergency Workflow Logging
    # ════════════════════════════════════════════════════════════════

    async def log_emergency_event(
        self,
        *,
        severity: str,
        event: str,
    ) -> None:
        """
        Crisis workflow logging.
        """

        payload = {
            "type":
                "emergency",
            "severity":
                severity,
            "event":
                event,
            "request_id":
                request_id_context
                .get(),
        }

        logger.bind(
            category="emergency"
        ).warning(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Exception Logging
    # ════════════════════════════════════════════════════════════════

    async def log_exception(
        self,
        exception: Exception,
        *,
        context:
        Optional[
            Dict[str, Any]
        ] = None,
    ) -> None:
        """
        Production-safe exception logging.
        """

        sanitized_trace = (
            self
            .sanitize_log_data(
                traceback.format_exc()
            )
        )

        payload = {
            "type":
                "exception",
            "error":
                str(exception),
            "context":
                context or {},
            "request_id":
                request_id_context
                .get(),
        }

        logger.bind(
            category="exception"
        ).error(
            json.dumps(
                payload
            )
        )

        logger.debug(
            sanitized_trace
        )

    # ════════════════════════════════════════════════════════════════
    # Performance Monitoring
    # ════════════════════════════════════════════════════════════════

    async def log_performance(
        self,
        *,
        operation: str,
        duration_ms: float,
    ) -> None:
        """
        Lightweight performance monitoring.
        """

        payload = {
            "type":
                "performance",
            "operation":
                operation,
            "duration_ms":
                duration_ms,
        }

        logger.bind(
            category="performance"
        ).info(
            json.dumps(
                payload
            )
        )

    # ════════════════════════════════════════════════════════════════
    # Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate logging infrastructure.
        """

        try:

            logger.info(
                """
                Logger health check
                """
            )

            return {
                "healthy": True,
                "logger":
                    "operational",
                "environment":
                    self.environment,
            }

        except Exception as e:

            return {
                "healthy": False,
                "error": str(e),
            }


# ════════════════════════════════════════════════════════════════════
# Uvicorn Log Interception
# ════════════════════════════════════════════════════════════════════

class InterceptHandler(
    logging.Handler
):
    """
    Redirect standard logging
    into Loguru pipeline.
    """

    def emit(
        self,
        record,
    ) -> None:

        try:

            level = logger.level(
                record.levelname
            ).name

        except Exception:

            level = (
                record.levelno
            )

        logger.log(
            level,
            record.getMessage(),
        )


# ════════════════════════════════════════════════════════════════════
# Global Logger Initialization
# ════════════════════════════════════════════════════════════════════

logging.basicConfig(
    handlers=[
        InterceptHandler()
    ],
    level=0,
    force=True,
)

logger_manager = (
    LoggerManager()
)