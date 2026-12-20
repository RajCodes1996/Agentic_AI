
from enum import Enum
from pydantic import BaseModel, Field


class EmailCategory(str, Enum):
    WORK = "work"
    PERSONAL = "personal"
    PROMOTIONAL = "promotional"
    FINANCE = "finance"
    TECHNICAL = "technical"
    OTHER = "other"


class EmailUrgency(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EmailSentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class EmailSummaryOutput(BaseModel):
    """Structured email summary."""

    summary: str = Field(
        min_length=1,
        description="Concise summary of the email."
    )

    key_points: list[str] = Field(
        default_factory=list,
        description="Important points from the email."
    )

    action_items: list[str] = Field(
        default_factory=list,
        description="Tasks or actions requested in the email."
    )


class EmailClassificationOutput(BaseModel):
    """Structured email classification."""

    category: EmailCategory

    urgency: EmailUrgency

    sentiment: EmailSentiment

    reason: str = Field(
        min_length=1,
        description="Reason behind the classification."
    )


class EmailExtractionOutput(BaseModel):
    """Structured information extracted from an email."""

    sender: str | None = None

    recipients: list[str] = Field(
        default_factory=list
    )

    mentioned_names: list[str] = Field(
        default_factory=list
    )

    mentioned_dates: list[str] = Field(
        default_factory=list
    )

    deadlines: list[str] = Field(
        default_factory=list
    )

    action_items: list[str] = Field(
        default_factory=list
    )

    key_details: list[str] = Field(
        default_factory=list
    )


class EmailReplyOutput(BaseModel):
    """Structured email reply."""

    subject: str = Field(min_length=1)

    greeting: str = Field(min_length=1)

    body: str = Field(min_length=1)

    closing: str = Field(min_length=1)

    tone: str = Field(
        description="Tone used in the generated reply."
    )
