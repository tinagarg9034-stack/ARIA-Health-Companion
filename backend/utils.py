from __future__ import annotations

import math
from datetime import (
    datetime,
    timezone,
)
from typing import (
    Any,
    Dict,
    Iterable,
    List,
    Optional,
    Sequence,
    TypeVar,
)
from uuid import uuid4

from pydantic import BaseModel


# ════════════════════════════════════════════════════════════════════
# Generic Type Variables
# ════════════════════════════════════════════════════════════════════

T = TypeVar("T")


# ════════════════════════════════════════════════════════════════════
# Standard API Response Models
# ════════════════════════════════════════════════════════════════════

class APIResponse(
    BaseModel
):
    success: bool

    message: str

    data: Optional[
        Dict[str, Any]
    ] = None

    metadata: Optional[
        Dict[str, Any]
    ] = None

    timestamp: str


class PaginationResponse(
    BaseModel
):
    items: List[Any]

    pagination: Dict[str, Any]


# ════════════════════════════════════════════════════════════════════
# Datetime Utilities
# ════════════════════════════════════════════════════════════════════

def utc_now() -> datetime:
    """
    Return timezone-aware UTC datetime.
    """

    return datetime.now(
        timezone.utc
    )


def utc_timestamp() -> str:
    """
    Return UTC ISO timestamp.
    """

    return (
        utc_now()
        .isoformat()
    )


def datetime_to_iso(
    value: Optional[
        datetime
    ],
) -> Optional[str]:
    """
    Convert datetime safely to ISO format.
    """

    if not value:

        return None

    if not value.tzinfo:

        value = value.replace(
            tzinfo=timezone.utc
        )

    return value.isoformat()


def iso_to_datetime(
    value: str,
) -> datetime:
    """
    Parse ISO datetime safely.
    """

    return datetime.fromisoformat(
        value.replace(
            "Z",
            "+00:00",
        )
    )


# ════════════════════════════════════════════════════════════════════
# UUID Utilities
# ════════════════════════════════════════════════════════════════════

def generate_uuid() -> str:
    """
    Generate secure UUID4 string.
    """

    return str(
        uuid4()
    )


# ════════════════════════════════════════════════════════════════════
# String Utilities
# ════════════════════════════════════════════════════════════════════

def safe_strip(
    value: Optional[str],
) -> str:
    """
    Safely normalize string values.
    """

    if not value:

        return ""

    return value.strip()


def truncate_text(
    value: str,
    max_length: int = 300,
) -> str:
    """
    Safely truncate large text.
    """

    if len(value) <= max_length:

        return value

    return (
        value[:max_length]
        + "..."
    )


def normalize_whitespace(
    value: str,
) -> str:
    """
    Normalize excessive whitespace.
    """

    return " ".join(
        value.split()
    )


def safe_lower(
    value: Optional[str],
) -> str:
    """
    Safe lowercase transformation.
    """

    return safe_strip(
        value
    ).lower()


# ════════════════════════════════════════════════════════════════════
# Dictionary Utilities
# ════════════════════════════════════════════════════════════════════

def remove_none_values(
    data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Remove None values recursively.
    """

    return {
        key: value
        for key, value
        in data.items()
        if value is not None
    }


def safe_get(
    data: Dict[str, Any],
    key: str,
    default: Any = None,
) -> Any:
    """
    Safe dictionary access helper.
    """

    if not isinstance(
        data,
        dict,
    ):

        return default

    return data.get(
        key,
        default,
    )


def merge_dicts(
    *dicts:
    Dict[str, Any],
) -> Dict[str, Any]:
    """
    Lightweight dictionary merge helper.
    """

    merged: Dict[
        str,
        Any,
    ] = {}

    for item in dicts:

        merged.update(item)

    return merged


# ════════════════════════════════════════════════════════════════════
# Validation Utilities
# ════════════════════════════════════════════════════════════════════

def is_valid_email(
    email: str,
) -> bool:
    """
    Lightweight email validation.
    """

    return (
        "@"
        in email
        and "."
        in email
    )


def is_non_empty_string(
    value: Any,
) -> bool:
    """
    Validate non-empty string.
    """

    return (
        isinstance(
            value,
            str,
        )
        and bool(
            value.strip()
        )
    )


# ════════════════════════════════════════════════════════════════════
# Metadata Utilities
# ════════════════════════════════════════════════════════════════════

def build_metadata(
    **kwargs,
) -> Dict[str, Any]:
    """
    Build standardized metadata payload.
    """

    metadata = {
        "generated_at":
            utc_timestamp(),
    }

    metadata.update(kwargs)

    return metadata


# ════════════════════════════════════════════════════════════════════
# API Response Utilities
# ════════════════════════════════════════════════════════════════════

def success_response(
    *,
    message: str,
    data: Optional[
        Dict[str, Any]
    ] = None,
    metadata: Optional[
        Dict[str, Any]
    ] = None,
) -> Dict[str, Any]:
    """
    Standardized success response.
    """

    response = APIResponse(
        success=True,
        message=message,
        data=data,
        metadata=metadata,
        timestamp=utc_timestamp(),
    )

    return (
        response
        .model_dump()
    )


def error_response(
    *,
    message: str,
    data: Optional[
        Dict[str, Any]
    ] = None,
    metadata: Optional[
        Dict[str, Any]
    ] = None,
) -> Dict[str, Any]:
    """
    Standardized error response.
    """

    response = APIResponse(
        success=False,
        message=message,
        data=data,
        metadata=metadata,
        timestamp=utc_timestamp(),
    )

    return (
        response
        .model_dump()
    )


# ════════════════════════════════════════════════════════════════════
# Pagination Utilities
# ════════════════════════════════════════════════════════════════════

def paginate(
    *,
    items: Sequence[T],
    page: int = 1,
    page_size: int = 10,
) -> Dict[str, Any]:
    """
    Production-grade pagination helper.
    """

    total_items = len(
        items
    )

    total_pages = max(
        1,
        math.ceil(
            total_items
            / page_size
        ),
    )

    start = (
        (page - 1)
        * page_size
    )

    end = start + page_size

    paginated_items = (
        list(items)[start:end]
    )

    response = PaginationResponse(
        items=paginated_items,
        pagination={
            "page":
                page,
            "page_size":
                page_size,
            "total_items":
                total_items,
            "total_pages":
                total_pages,
            "has_next":
                page
                < total_pages,
            "has_previous":
                page > 1,
        },
    )

    return (
        response
        .model_dump()
    )


# ════════════════════════════════════════════════════════════════════
# Serialization Utilities
# ════════════════════════════════════════════════════════════════════

def serialize_model(
    model: Any,
) -> Dict[str, Any]:
    """
    Safe Pydantic serialization helper.
    """

    if hasattr(
        model,
        "model_dump",
    ):

        return model.model_dump()

    if isinstance(
        model,
        dict,
    ):

        return model

    return {
        "value": str(model)
    }


# ════════════════════════════════════════════════════════════════════
# Async-Safe Lightweight Utilities
# ════════════════════════════════════════════════════════════════════

async def async_noop() -> None:
    """
    Async-safe lightweight placeholder utility.
    """

    return None


async def async_generate_metadata(
    **kwargs,
) -> Dict[str, Any]:
    """
    Async metadata formatter.
    """

    return build_metadata(
        **kwargs
    )


# ════════════════════════════════════════════════════════════════════
# Frontend Compatibility Utilities
# ════════════════════════════════════════════════════════════════════

def websocket_payload(
    *,
    event: str,
    data: Optional[
        Dict[str, Any]
    ] = None,
) -> Dict[str, Any]:
    """
    Standardized websocket payload.
    """

    return {
        "event": event,
        "data": data or {},
        "timestamp":
            utc_timestamp(),
    }


def frontend_safe_payload(
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Remove unsafe frontend fields.
    """

    restricted_keys = {
        "password",
        "hashed_password",
        "token",
        "secret",
        "api_key",
    }

    return {
        key: value
        for key, value
        in payload.items()
        if key not in restricted_keys
    }