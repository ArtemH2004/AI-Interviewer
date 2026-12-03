"""Request schemas and input validation."""
from pydantic import BaseModel, Field, field_validator

from .limits import (
    MAX_CONTEXT_LENGTH_CHARACTERS, DEFAULT_LANGUAGE, MIN_LANGUAGE_CODE_LENGTH, MAX_LANGUAGE_CODE_LENGTH, MAX_QUESTION_LENGTH_CHARACTERS,
)


class QuestionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_QUESTION_LENGTH_CHARACTERS)
    language: str = Field(
        default=DEFAULT_LANGUAGE, min_length=MIN_LANGUAGE_CODE_LENGTH, max_length=MAX_LANGUAGE_CODE_LENGTH, pattern=r"^[a-zA-Z-]+$"
    )
    context: str = Field(default="", max_length=MAX_CONTEXT_LENGTH_CHARACTERS)

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question must not be blank")
        return value.strip()
