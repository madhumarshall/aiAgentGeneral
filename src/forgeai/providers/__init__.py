"""Provider registry. Only implemented providers are listed as usable."""

from __future__ import annotations

from collections.abc import Callable

from forgeai.config.settings import Settings
from forgeai.providers.anthropic_provider import AnthropicProvider
from forgeai.providers.base import (
    Capabilities,
    ModelInfo,
    ModelProvider,
    ModelResponse,
    ProviderError,
    ToolCall,
    ToolSpec,
    Usage,
)
from forgeai.providers.compat_provider import OpenAICompatibleProvider
from forgeai.providers.openai_provider import OpenAIProvider

ProviderFactory = Callable[[str | None, Settings], ModelProvider]


OLLAMA_URL = "http://localhost:11434/v1"


def _compat(name: str, base_url: str) -> ProviderFactory:
    return lambda key, s: OpenAICompatibleProvider(name, key, base_url)


def _custom(key: str | None, s: Settings) -> ModelProvider:
    if not s.base_url:
        raise ProviderError("openai-compatible needs a base URL (run 'forgeai setup' or 'forgeai config set base_url <url>').", "bad_request")
    return OpenAICompatibleProvider("openai-compatible", key, s.base_url)


PROVIDERS: dict[str, ProviderFactory] = {
    "openai": lambda key, s: OpenAIProvider(key, base_url=s.base_url),
    "anthropic": lambda key, s: AnthropicProvider(key),
    "kimi": _compat("kimi", "https://api.moonshot.ai/v1"),
    "deepseek": _compat("deepseek", "https://api.deepseek.com/v1"),
    "gemini": _compat("gemini", "https://generativelanguage.googleapis.com/v1beta/openai/"),
    "openrouter": _compat("openrouter", "https://openrouter.ai/api/v1"),
    "ollama": lambda key, s: OpenAICompatibleProvider("ollama", key, s.base_url or OLLAMA_URL),
    "openai-compatible": _custom,
}

# label shown in the setup wizard, whether an API key is needed, env var holding the key
PROVIDER_INFO: dict[str, dict] = {
    "openai": {"label": "OpenAI (GPT models) - Responses API", "needs_key": True, "env": "OPENAI_API_KEY"},
    "anthropic": {"label": "Anthropic (Claude) - Messages API", "needs_key": True, "env": "ANTHROPIC_API_KEY"},
    "kimi": {"label": "Kimi / Moonshot AI (OpenAI-compatible)", "needs_key": True, "env": "MOONSHOT_API_KEY"},
    "deepseek": {"label": "DeepSeek (OpenAI-compatible)", "needs_key": True, "env": "DEEPSEEK_API_KEY"},
    "gemini": {"label": "Google Gemini (OpenAI-compatible endpoint)", "needs_key": True, "env": "GEMINI_API_KEY"},
    "openrouter": {"label": "OpenRouter - many vendors, one key", "needs_key": True, "env": "OPENROUTER_API_KEY"},
    "ollama": {"label": "Ollama - local models, no key (server must be running)", "needs_key": False, "env": "OLLAMA_API_KEY"},
    "openai-compatible": {"label": "Other OpenAI-compatible endpoint (you give the URL)", "needs_key": True, "env": "OPENAI_COMPATIBLE_API_KEY"},
}

# Nothing is "planned only" any more; kept so older code/tests that import it keep working.
PLANNED_PROVIDERS: dict[str, str] = {}


def provider_needs_key(name: str) -> bool:
    return PROVIDER_INFO.get(name, {}).get("needs_key", True)


def register_provider(name: str, factory: ProviderFactory) -> None:
    """Extension point: add a provider adapter without touching the agent loop."""
    PROVIDERS[name] = factory


def build_provider(name: str, api_key: str | None, settings: Settings) -> ModelProvider:
    if name in PLANNED_PROVIDERS:
        raise ProviderError(f"Provider '{name}' is planned but not implemented yet.", "not_implemented")
    if name not in PROVIDERS:
        raise ProviderError(f"Unknown provider '{name}'. Available: {', '.join(sorted(PROVIDERS))}", "unknown")
    return PROVIDERS[name](api_key, settings)


__all__ = [
    "PLANNED_PROVIDERS", "PROVIDERS", "Capabilities", "ModelInfo", "ModelProvider", "ModelResponse",
    "OpenAIProvider", "ProviderError", "ToolCall", "ToolSpec", "Usage", "build_provider", "register_provider",
    "AnthropicProvider", "OpenAICompatibleProvider", "PROVIDER_INFO", "provider_needs_key",
]  # fmt: skip
