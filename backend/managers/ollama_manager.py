"""Shared Ollama transport and HTTP error handling."""
from http import HTTPStatus

import httpx
from fastapi import HTTPException

from backend.constants import (
    MODEL_TIMEOUT_ERROR_TEMPLATE,
    MODEL_UNAVAILABLE_ERROR_TEMPLATE,
    OLLAMA_REQUEST_ERROR,
    OLLAMA_TAGS_ENDPOINT,
    OLLAMA_UNAVAILABLE_ERROR,
    STATUS_MODEL_MISSING,
    STATUS_READY,
    STATUS_UNAVAILABLE,
)

from backend.config import MODEL_HEALTH_TIMEOUT_SECONDS, OLLAMA_BASE_URL


class OllamaManager:
    def __init__(self, model_name: str, timeout_seconds: float):
        self.model_name = model_name
        self.timeout_seconds = timeout_seconds

    async def post(self, endpoint: str, payload: dict) -> httpx.Response:
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(
                    f"{OLLAMA_BASE_URL}{endpoint}",
                    json={"model": self.model_name, **payload},
                )
        except httpx.TimeoutException as exc:
            raise HTTPException(
                HTTPStatus.GATEWAY_TIMEOUT,
                MODEL_TIMEOUT_ERROR_TEMPLATE.format(model_name=self.model_name),
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                HTTPStatus.SERVICE_UNAVAILABLE,
                OLLAMA_UNAVAILABLE_ERROR,
            ) from exc
        self._check_response(response)
        return response

    def _check_response(self, response: httpx.Response) -> None:
        if response.status_code == HTTPStatus.NOT_FOUND:
            raise HTTPException(
                HTTPStatus.SERVICE_UNAVAILABLE,
                MODEL_UNAVAILABLE_ERROR_TEMPLATE.format(model_name=self.model_name),
            )
        if response.is_error:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, OLLAMA_REQUEST_ERROR)

    async def health(self) -> str:
        try:
            async with httpx.AsyncClient(timeout=MODEL_HEALTH_TIMEOUT_SECONDS) as client:
                response = await client.get(f"{OLLAMA_BASE_URL}{OLLAMA_TAGS_ENDPOINT}")
                response.raise_for_status()
                models = response.json()["models"]
                return STATUS_READY if any(model["name"] == self.model_name for model in models) else STATUS_MODEL_MISSING
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return STATUS_UNAVAILABLE
