"""Local interview answer generation through Ollama's chat API."""
from http import HTTPStatus

import httpx
from fastapi import HTTPException

from backend.constants import (
    EMPTY_ANSWER_ERROR,
    INVALID_ANSWER_ERROR,
    OLLAMA_CHAT_ENDPOINT,
    SYSTEM_MESSAGE_ROLE,
    USER_MESSAGE_ROLE,
)

from backend.config import (
    ANSWER_STREAM_ENABLED,
    ANSWER_TEMPERATURE,
    ANSWER_THINKING_ENABLED,
    MAX_ANSWER_TOKENS,
    QWEN_MODEL_NAME,
    QWEN_REQUEST_TIMEOUT_SECONDS,
)
from backend.managers.ollama_manager import OllamaManager
from backend.prompts import INTERVIEW_SYSTEM_PROMPT_TEMPLATE, INTERVIEW_USER_PROMPT_TEMPLATE


class QwenService:
    def __init__(self, manager: OllamaManager | None = None):
        self.manager = manager if manager is not None else OllamaManager(QWEN_MODEL_NAME, QWEN_REQUEST_TIMEOUT_SECONDS)

    async def generate_answer(self, text: str, language: str, context: str = "") -> dict:
        response = await self.manager.post(OLLAMA_CHAT_ENDPOINT, {
            "messages": self._build_messages(text, language, context),
            "stream": ANSWER_STREAM_ENABLED,
            "think": ANSWER_THINKING_ENABLED,
            "options": {"temperature": ANSWER_TEMPERATURE, "num_predict": MAX_ANSWER_TOKENS},
        })
        return {"success": True, "answer": self._parse_answer(response), "model": self.manager.model_name}

    @staticmethod
    def _build_messages(text: str, language: str, context: str) -> list[dict[str, str]]:
        return [
            {"role": SYSTEM_MESSAGE_ROLE, "content": INTERVIEW_SYSTEM_PROMPT_TEMPLATE.format(language=language)},
            {"role": USER_MESSAGE_ROLE, "content": INTERVIEW_USER_PROMPT_TEMPLATE.format(text=text, context=context)},
        ]

    @staticmethod
    def _parse_answer(response: httpx.Response) -> str:
        try:
            answer = response.json()["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError(EMPTY_ANSWER_ERROR)
            return answer.strip()
        except (ValueError, KeyError, TypeError) as exc:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, INVALID_ANSWER_ERROR) from exc

    async def health(self) -> str:
        return await self.manager.health()
