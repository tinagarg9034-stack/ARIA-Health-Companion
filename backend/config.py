from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseConfig(BaseSettings):
    """
    Base settings configuration.
    Automatically loads values from .env
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        
    )


class AppSettings(BaseConfig):
    APP_NAME: str = "ARIA Health Companion"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    API_V1_PREFIX: str = "/api/v1"

    CORS_ORIGINS: str = (
        "http://localhost:3000,"
        "http://localhost:5173,"
        "http://127.0.0.1:5500"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
        ]

class SupabaseSettings(BaseConfig):
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_KEY: str
    DATABASE_URL: str

    AUDIO_STORAGE_BUCKET: str = "health-audio"

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        if not value.startswith(("postgresql://","postgres://")):
            raise ValueError(
                "DATABASE_URL must start with postgresql:// or postgres://"
            )
        return value

class GroqSettings(BaseConfig):
    GROQ_API_KEY: str

    GROQ_MODEL: str = "openai/gpt-oss-20b"

    GROQ_MAX_TOKENS: int = 512
    GROQ_TEMPERATURE: float = 0.6
    GROQ_TOP_P: float = 0.9
    GROQ_CONTEXT_WINDOW: int = 8192
    GROQ_TIMEOUT_SECONDS: int = 60
    GROQ_MAX_RETRIES: int = 3

    @field_validator("GROQ_TEMPERATURE")
    @classmethod
    def validate_temperature(cls, value: float) -> float:
        if not 0 <= value <= 2:
            raise ValueError(
                "GROQ_TEMPERATURE must be between 0 and 2"
            )
        return value


class AISettings(BaseConfig):
    WHISPER_MODEL: str = "base"
    WHISPER_DEVICE: str = "cpu"
    WHISPER_THREADS: int = 4

    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    EMBEDDING_BATCH_SIZE: int = 32

    MEMORY_TOP_K: int = 5
    MEMORY_DAYS_BACK: int = 30
    PGVECTOR_RPC_FUNCTION: str = "match_context_memories"
    PGVECTOR_TABLE: str = "memories"


class JWTSettings(BaseConfig):
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"

    JWT_EXPIRE_MINUTES: int = 1440
    JWT_REFRESH_EXPIRE_DAYS: int = 30

    @field_validator("JWT_SECRET")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError(
                "JWT_SECRET must be at least 32 characters"
            )
        return value

class OAuthSettings(BaseConfig):
        GOOGLE_CLIENT_ID: str= ""
        GOOGLE_CLIENT_SECRET: str= ""
        GOOGLE_REDIRECT_URI: str= ""
        
class SecuritySettings(BaseConfig):
    SECRET_KEY: str

    BCRYPT_ROUNDS: int = 12
    RATE_LIMIT_PER_MINUTE: int = 30

    MAX_AUDIO_SIZE_MB: int = 10
    MAX_TEXT_INPUT_LENGTH: int = 2000
    

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError(
                "SECRET_KEY must be at least 32 characters"
            )
        return value


class SchedulerSettings(BaseConfig):
    SCHEDULER_TIMEZONE: str = "Asia/Kolkata"

    NUDGE_INTERVAL_MINUTES: int = 15
    MAX_NUDGES_PER_DAY: int = 8

    DEFAULT_QUIET_HOUR_START: int = 22
    DEFAULT_QUIET_HOUR_END: int = 7


class WebSocketSettings(BaseConfig):
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MAX_CONNECTIONS: int = 100
    WS_MAX_MESSAGE_SIZE: int = 1048576
    WS_URL_PREFIX: str = "/ws"


class LoggingSettings(BaseConfig):
    LOG_LEVEL: str = "INFO"

    LOG_FILE: str = "logs/aria.log"
    LOG_ROTATION: str = "10 MB"
    LOG_RETENTION: str = "7 days"

    LOG_FORMAT: str = "text"
    LOG_REQUESTS: bool = True

class Settings(
    AppSettings,
    SupabaseSettings,
    GroqSettings,
    AISettings,
    JWTSettings,
    SecuritySettings,
    SchedulerSettings,
    WebSocketSettings,
    LoggingSettings,
    OAuthSettings,
):
    """
    Main application settings object.
    """
    pass

@lru_cache
def get_settings() -> Settings:
    """
    Returns cached singleton settings instance.
    """
    return Settings()


# Global settings object
settings : Settings = get_settings()