from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppSettings:
	app_name: str
	app_description: str
	llm_provider: str
	llm_model: str
	openai_api_key: str | None
	gemini_api_key: str | None
	ollama_url: str
	isaac_stage_units: float
	isaac_asset_root: str
	isaac_default_floor_width: float
	isaac_default_floor_length: float


def _resolve_provider(explicit_provider: str | None, openai_api_key: str | None, gemini_api_key: str | None) -> str:
	if explicit_provider:
		return explicit_provider.strip().lower()

	if openai_api_key:
		return "openai"

	if gemini_api_key:
		return "gemini"

	return "ollama"


def load_settings() -> AppSettings:
	openai_api_key = os.getenv("OPENAI_API_KEY")
	gemini_api_key = os.getenv("GEMINI_API_KEY")
	ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434/v1")
	provider = _resolve_provider(os.getenv("LLM_PROVIDER"), openai_api_key, gemini_api_key)

	default_model = {
		"openai": "gpt-4o-mini",
		"gemini": "gemini-2.0-flash",
		"ollama": "llama3.1",
	}.get(provider, os.getenv("LLM_MODEL", "llama3.1"))

	return AppSettings(
		app_name=os.getenv("APP_NAME", "WarehouseMind"),
		app_description=os.getenv("APP_DESCRIPTION", "AI Warehouse Operating System"),
		llm_provider=provider,
		llm_model=os.getenv("LLM_MODEL", default_model),
		openai_api_key=openai_api_key,
		gemini_api_key=gemini_api_key,
		ollama_url=ollama_url,
		isaac_stage_units=float(os.getenv("ISAAC_STAGE_UNITS", "1.0")),
		isaac_asset_root=os.getenv("ISAAC_ASSET_ROOT", "assets/isaac"),
		isaac_default_floor_width=float(os.getenv("ISAAC_DEFAULT_FLOOR_WIDTH", "20.0")),
		isaac_default_floor_length=float(os.getenv("ISAAC_DEFAULT_FLOOR_LENGTH", "20.0")),
	)