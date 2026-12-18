from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    """
    Base reusable production schema.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        use_enum_values=True,
        extra="ignore",
        validate_assignment=True,
    )


class TimestampSchema(BaseSchema):
    """
    Base timestamp schema.
    """

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class UUIDSchema(TimestampSchema):
    """
    UUID-enabled schema.
    """

    id: UUID = Field(default_factory=uuid4)