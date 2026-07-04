from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
from typing import Any

from config.settings import AppSettings


class LLMError(RuntimeError):
    pass


@dataclass(frozen=True)
class LLMRequest:
    prompt: str
    system_prompt: str | None = None
    temperature: float = 0.2


@dataclass(frozen=True)
class LLMResult:
    text: str
    raw: Any | None = None


class BaseLLM(ABC):
    def __init__(self, model_name: str) -> None:
        self._model_name = model_name

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    @abstractmethod
    def provider_name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def generate_text(self, request: LLMRequest) -> LLMResult:
        raise NotImplementedError

    def generate_json(self, request: LLMRequest) -> dict[str, Any]:
        result = self.generate_text(request)
        try:
            parsed = json.loads(result.text)
        except json.JSONDecodeError as exc:
            raise LLMError(
                f"{self.provider_name} returned invalid JSON for model {self.model_name}."
            ) from exc

        if not isinstance(parsed, dict):
            raise LLMError(
                f"{self.provider_name} JSON response must be an object for model {self.model_name}."
            )

        return parsed


class OpenAIProvider(BaseLLM):
    @property
    def provider_name(self) -> str:
        return "openai"

    def __init__(self, model_name: str, api_key: str, base_url: str | None = None) -> None:
        super().__init__(model_name)
        self._api_key = api_key
        self._base_url = base_url
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI

            kwargs: dict[str, Any] = {"api_key": self._api_key}
            if self._base_url:
                kwargs["base_url"] = self._base_url
            self._client = OpenAI(**kwargs)
        return self._client

    def generate_text(self, request: LLMRequest) -> LLMResult:
        messages: list[dict[str, str]] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        response = self._get_client().chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=request.temperature,
        )
        text = response.choices[0].message.content or ""
        return LLMResult(text=text, raw=response)


class GeminiProvider(BaseLLM):
    @property
    def provider_name(self) -> str:
        return "gemini"

    def __init__(self, model_name: str, api_key: str) -> None:
        super().__init__(model_name)
        self._api_key = api_key
        self._client = None

    def _get_client(self):
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self._api_key)
        return self._client

    def generate_text(self, request: LLMRequest) -> LLMResult:
        prompt = request.prompt if request.system_prompt is None else f"{request.system_prompt}\n\n{request.prompt}"
        response = self._get_client().models.generate_content(
            model=self.model_name,
            contents=prompt,
        )
        text = getattr(response, "text", "") or ""
        return LLMResult(text=text, raw=response)


class OllamaProvider(BaseLLM):
    @property
    def provider_name(self) -> str:
        return "ollama"

    def __init__(self, model_name: str, base_url: str) -> None:
        super().__init__(model_name)
        self._base_url = base_url
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key="ollama", base_url=self._base_url)
        return self._client

    def generate_text(self, request: LLMRequest) -> LLMResult:
        messages: list[dict[str, str]] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})

        response = self._get_client().chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=request.temperature,
        )
        text = response.choices[0].message.content or ""
        return LLMResult(text=text, raw=response)


def create_llm(settings: AppSettings) -> BaseLLM:
    provider = settings.llm_provider.strip().lower()

    if provider == "openai":
        if not settings.openai_api_key:
            raise LLMError("OPENAI_API_KEY is required when LLM_PROVIDER=openai.")
        return OpenAIProvider(settings.llm_model, settings.openai_api_key)

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise LLMError("GEMINI_API_KEY is required when LLM_PROVIDER=gemini.")
        return GeminiProvider(settings.llm_model, settings.gemini_api_key)

    if provider == "ollama":
        return OllamaProvider(settings.llm_model, settings.ollama_url)

    raise LLMError(f"Unsupported LLM provider: {settings.llm_provider}")