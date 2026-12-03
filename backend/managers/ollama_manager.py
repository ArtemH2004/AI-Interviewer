"""Shared Ollama transport and HTTP error handling."""
from http import HTTPStatus

import httpx
from fastapi import HTTPException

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
                f"Model {self.model_name} timed out. Retry or increase the request timeout.",
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                HTTPStatus.SERVICE_UNAVAILABLE,
                "Ollama is unavailable. Start Ollama and check OLLAMA_BASE_URL.",
            ) from exc
        self._check_response(response)
        return response

    def _check_response(self, response: httpx.Response) -> None:
        if response.status_code == HTTPStatus.NOT_FOUND:
            raise HTTPException(
                HTTPStatus.SERVICE_UNAVAILABLE,
                f"Model unavailable. Run: ollama pull {self.model_name}",
            )
        if response.is_error:
            raise HTTPException(HTTPStatus.BAD_GATEWAY, "Ollama request failed. Check Ollama logs.")

    async def health(self) -> str:
        try:
            async with httpx.AsyncClient(timeout=MODEL_HEALTH_TIMEOUT_SECONDS) as client:
                response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
                response.raise_for_status()
                models = response.json()["models"]
                return "ready" if any(model["name"] == self.model_name for model in models) else "model_missing"
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return "unavailable"
