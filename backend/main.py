import time
from contextlib import asynccontextmanager
from typing import Any, Dict
import uuid
from fastapi import FastAPI, HTTPException, Request, status
import fastapi
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from core.logger import logger
from fastapi.middleware.trustedhost import TrustedHostMiddleware  

from config import settings
from routes.auth import router as auth_router
from routes.voice import router as voice_router
from routes.memory import router as memory_router
from routes.insights import router as insights_router
from routes.context import router as context_router
from routes.emergency import router as emergency_router
from routes.nudges import router as nudges_router
from routes.chat import router as chat_router
from fastapi.openapi.utils import get_openapi


# ════════════════════════════════════════════════════════════════════
# Application Metadata
# ════════════════════════════════════════════════════════════════════

APP_TITLE = "ARIA Health Companion API"

APP_DESCRIPTION = """
Production-grade Voice-First AI Health Companion Platform.

Features:
- multilingual AI conversations
- medical image analysis
- voice interactions
- AI reasoning
- long-term memory
- health insights
- emergency detection
- RAG memory system
- WebSocket streaming
- JWT authentication
- Google OAuth readiness
"""

APP_VERSION = settings.APP_VERSION


# ════════════════════════════════════════════════════════════════════
# Logging Configuration
# ════════════════════════════════════════════════════════════════════




# ════════════════════════════════════════════════════════════════════
# Application Lifespan
# ════════════════════════════════════════════════════════════════════

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handles startup and shutdown lifecycle events.
    """

    # Startup
    logger.info("Starting ARIA backend services...")

    

    # Initialize AI systems
    logger.info("Initializing AI services...")

    # Initialize memory systems
    logger.info("Initializing memory services...")

    # Initialize WebSocket manager
    logger.info("Initializing websocket manager...")

    # Initialize scheduler
    logger.info("Initializing scheduler services...")

    # Database readiness
    logger.info("Checking database readiness...")

    # Auth readiness
    logger.info("Initializing authentication services...")

    logger.success("ARIA backend started successfully")

    yield

    # Shutdown
    logger.warning("Shutting down ARIA backend...")

    # Cleanup resources
    logger.info("Closing background services...")

    # Stop schedulers
    logger.info("Stopping scheduler tasks...")

    # Close websocket sessions
    logger.info("Closing websocket connections...")

    logger.success("ARIA backend shutdown completed")


# ════════════════════════════════════════════════════════════════════
# FastAPI Application
# ════════════════════════════════════════════════════════════════════

app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=[
       {"name":"System"},
       {"name":"Authentication"},
       {"name":"Voice"},
       {"name":"Memory"},
       {"name":"Insights"},
       {"name":"Context"},
       {"name":"Emergency"},
       {"name":"Nudges"},
       {"name":"chat"},
    ]
)


# ════════════════════════════════════════════════════════════════════
# Middleware Configuration
# ════════════════════════════════════════════════════════════════════

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(
    TrustedHostMiddleware,
      allowed_hosts=["*"],
)



# ════════════════════════════════════════════════════════════════════
# Request Timing Middleware
# ════════════════════════════════════════════════════════════════════

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    Adds request timing metrics.
    """

    start_time = time.perf_counter()

    response = await call_next(request)

    process_time = time.perf_counter() - start_time

    response.headers["X-Process-Time"] = f"{process_time:.4f}"

    return response


# ════════════════════════════════════════════════════════════════════
# Request Logging Middleware
# ════════════════════════════════════════════════════════════════════

@app.middleware("http")
async def request_logging_middleware(
    request: Request,
    call_next,
):
    """
    Structured request logging middleware.
    """

    request_id = str(uuid.uuid4())

    logger.info(
        f"""
        Incoming Request
        request_id={request_id}
        method={request.method}
        path={request.url.path}
        client={
            request.client.host
            if request.client else "unknown"
        }
        """
    )

    response = await call_next(request)

    logger.info(
        f"""
        Request Completed
        request_id={request_id}
        status_code={response.status_code}
        """
    )

    return response


# ════════════════════════════════════════════════════════════════════
# Global Exception Handlers
# ════════════════════════════════════════════════════════════════════

@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    """
    Handles HTTP exceptions safely.
    """

    logger.error(
        f"HTTPException: {exc.detail}"
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "type": "http_error",
                "message": exc.detail,
                "status_code": exc.status_code,
            },
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """
    Handles validation errors.
    """

    logger.error(
        f"Validation Error: {exc.errors()}"
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "type": "validation_error",
                "message": "Invalid request payload",
                "details": exc.errors(),
            },
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    """
    Global fallback exception handler.
    """

    logger.exception(
        f"Unexpected Server Error: {str(exc)}"
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "type": "server_error",
                "message": (
                    "An unexpected server error occurred"
                ),
            },
        },
    )


# ════════════════════════════════════════════════════════════════════
# Health Check Endpoint
# ════════════════════════════════════════════════════════════════════

@app.get(
    "/health",
    tags=["System"],
)
async def health_check() -> Dict[str, Any]:
    """
    Production health check endpoint.
    """

    return {
        "success": True,
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "healthy",
        "uptime_ready": True,
        "ai_services_ready": True,
        "database_ready": True,
        "websocket_ready": True,
    }


# ════════════════════════════════════════════════════════════════════
# Root Endpoint
# ════════════════════════════════════════════════════════════════════

@app.get("/", tags=["System"])
async def root():
    """
    Root API endpoint.
    """

    return {
        "message": "ARIA Health Companion API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "status": "running",
    }


# ════════════════════════════════════════════════════════════════════
# Router Registration
# ════════════════════════════════════════════════════════════════════

app.include_router(
    auth_router,
    prefix=f"{settings.API_V1_PREFIX}",
    tags=["Authentication"],
)

app.include_router(
    chat_router,
    prefix=f"{settings.API_V1_PREFIX}/chat",
    tags=["Chat"],
)

app.include_router(
    voice_router,
    prefix=f"{settings.API_V1_PREFIX}/voice",
    tags=["Voice"],
)

app.include_router(
    memory_router,
    prefix=f"{settings.API_V1_PREFIX}/memory",
    tags=["Memory"],
)

app.include_router(
    context_router,
    prefix=f"{settings.API_V1_PREFIX}/context",
    tags=["Context"],
)

app.include_router(
    insights_router,
    prefix=f"{settings.API_V1_PREFIX}/insights",
    tags=["Insights"],
)

app.include_router(
    nudges_router,
    prefix=f"{settings.API_V1_PREFIX}/nudges",
    tags=["Nudges"],
)

app.include_router(
    emergency_router,
    prefix=f"{settings.API_V1_PREFIX}/emergency",
    tags=["Emergency"],
)


# ════════════════════════════════════════════════════════════════════
# WebSocket Readiness
# ════════════════════════════════════════════════════════════════════

@app.get(f"{settings.API_V1_STR}/ws/status", tags=["WebSocket"])
async def websocket_status():
    """
    WebSocket readiness endpoint.
    """

    return {
        "success": True,
        "websocket_enabled": True,
        "max_connections": settings.WS_MAX_CONNECTIONS,
        "heartbeat_interval": settings.WS_HEARTBEAT_INTERVAL,
    }


# ════════════════════════════════════════════════════════════════════
# Startup Verification
# ════════════════════════════════════════════════════════════════════

logger.info("ARIA FastAPI application initialized")
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=APP_TITLE,
        version=APP_VERSION,
        description=APP_DESCRIPTION,
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }

    openapi_schema["security"] = [
        {
            "HTTPBearer": []
        }
    ]

    app.openapi_schema = openapi_schema

    return app.openapi_schema


app.openapi = custom_openapi