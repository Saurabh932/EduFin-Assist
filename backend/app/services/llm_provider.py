
from typing import Any

import httpx

from app.core.config import settings


class LLMProviderError(Exception):
    pass


class OllamaProvider:

    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.ollama_model

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
    ) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "think": False,
            "format": json_schema,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0,
                "num_predict": 700,
            },
        }

        try:
            async with httpx.AsyncClient(
                timeout=settings.ollama_timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()

                result = response.json()
                content = result["message"]["content"]

                if not isinstance(content, str) or not content.strip():
                    raise LLMProviderError(
                        "Ollama returned an empty response."
                    )

                return content.strip()

        except httpx.TimeoutException as exc:
            raise LLMProviderError(
                "Ollama generation timed out."
            ) from exc

        except httpx.HTTPError as exc:
            raise LLMProviderError(
                "Unable to communicate with the Ollama service."
            ) from exc

        except (KeyError, ValueError) as exc:
            raise LLMProviderError(
                "Ollama returned an invalid response."
            ) from exc

    async def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "think": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0.1,
                "num_predict": 700,
            },
        }

        try:
            async with httpx.AsyncClient(
                timeout=settings.ollama_timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                response.raise_for_status()

                result = response.json()
                content = result["message"]["content"]

                if not isinstance(content, str) or not content.strip():
                    raise LLMProviderError(
                        "Ollama returned an empty response."
                    )

                return content.strip()

        except httpx.TimeoutException as exc:
            raise LLMProviderError(
                "Ollama generation timed out."
            ) from exc

        except httpx.HTTPError as exc:
            raise LLMProviderError(
                "Unable to communicate with the Ollama service."
            ) from exc

        except (KeyError, ValueError) as exc:
            raise LLMProviderError(
                "Ollama returned an invalid response."
            ) from exc
