"""Request schemas and input validation."""
from pydantic import BaseModel, Field, field_validator

from backend.constants import (
    BLANK_QUESTION_ERROR,
)

from .limits import (
    DEFAULT_LANGUAGE,
    LANGUAGE_CODE_PATTERN,
    MAX_CONTEXT_LENGTH_CHARACTERS,
    MAX_LANGUAGE_CODE_LENGTH,
    MAX_QUESTION_LENGTH_CHARACTERS,
    MIN_LANGUAGE_CODE_LENGTH,
    MIN_QUESTION_LENGTH_CHARACTERS,
)


class QuestionRequest(BaseModel):
    text: str = Field(min_length=MIN_QUESTION_LENGTH_CHARACTERS, max_length=MAX_QUESTION_LENGTH_CHARACTERS)
    language: str = Field(
        default=DEFAULT_LANGUAGE, min_length=MIN_LANGUAGE_CODE_LENGTH,
        max_length=MAX_LANGUAGE_CODE_LENGTH, pattern=LANGUAGE_CODE_PATTERN,
    )
    context: str = Field(default="", max_length=MAX_CONTEXT_LENGTH_CHARACTERS)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError(BLANK_QUESTION_ERROR)
        return value.strip()
