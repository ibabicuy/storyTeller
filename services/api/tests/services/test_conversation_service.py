"""Tests for conversation service package — config, base, and providers.

TDD RED phase: These tests define the expected behavior and will fail until
the conversation service package is implemented.
"""
from __future__ import annotations

import inspect

import pytest


def test_load_conversation_config_defaults() -> None:
    """load_conversation_config() with no env vars returns provider='ollama', model='llama3.2', num_ctx=4096."""
    from app.services.conversation.config import load_conversation_config

    config = load_conversation_config()

    assert config.provider == "ollama"
    assert config.model == "llama3.2"
    assert config.base_url == "http://ollama:11434"
    assert config.num_ctx == 4096


def test_conversation_config_openai_requires_allow_paid() -> None:
    """ConversationConfig with provider='openai' and allow_paid_provider=False raises ValueError."""
    from pydantic import ValidationError

    from app.services.conversation.config import ConversationConfig

    with pytest.raises((ValueError, ValidationError)):
        ConversationConfig(provider="openai", allow_paid_provider=False)


def test_conversation_config_openai_with_allow_paid_accepted() -> None:
    """ConversationConfig with provider='openai' and allow_paid_provider=True is accepted."""
    from app.services.conversation.config import ConversationConfig

    config = ConversationConfig(
        **{"allowPaidProvider": True},
        provider="openai",
        model="gpt-4o",
    )

    assert config.provider == "openai"
    assert config.allow_paid_provider is True


def test_get_conversation_provider_returns_ollama() -> None:
    """get_conversation_provider() with provider='ollama' returns OllamaConversationProvider."""
    from app.services.conversation.base import get_conversation_provider
    from app.services.conversation.config import ConversationConfig

    config = ConversationConfig(provider="ollama")
    provider = get_conversation_provider(config)

    assert provider.provider_name == "ollama"


def test_get_conversation_provider_returns_openai() -> None:
    """get_conversation_provider() with provider='openai' returns OpenAIConversationProvider."""
    from app.services.conversation.base import get_conversation_provider
    from app.services.conversation.config import ConversationConfig

    config = ConversationConfig(provider="openai", **{"allowPaidProvider": True})
    provider = get_conversation_provider(config)

    assert provider.provider_name == "openai"


def test_get_conversation_provider_raises_on_unknown() -> None:
    """get_conversation_provider() with unsupported provider raises ConversationError."""
    from app.services.conversation.base import ConversationError, get_conversation_provider
    from app.services.conversation.config import ConversationConfig

    # Use model_construct to bypass validation for testing
    config = ConversationConfig.model_construct(provider="unknown_llm")

    with pytest.raises(ConversationError):
        get_conversation_provider(config)


def test_ollama_provider_name() -> None:
    """OllamaConversationProvider.provider_name == 'ollama'."""
    from app.services.conversation.ollama_provider import OllamaConversationProvider

    provider = OllamaConversationProvider()
    assert provider.provider_name == "ollama"


def test_openai_provider_name() -> None:
    """OpenAIConversationProvider.provider_name == 'openai'."""
    from app.services.conversation.openai_provider import OpenAIConversationProvider

    provider = OpenAIConversationProvider()
    assert provider.provider_name == "openai"


def test_ollama_provider_stream_chat_is_async_generator() -> None:
    """OllamaConversationProvider.stream_chat is an async generator function."""
    from app.services.conversation.ollama_provider import OllamaConversationProvider

    provider = OllamaConversationProvider()
    assert inspect.isasyncgenfunction(provider.stream_chat), (
        "stream_chat must be an async generator function (async def ... yield ...)"
    )


def test_openai_provider_stream_chat_is_async_generator() -> None:
    """OpenAIConversationProvider.stream_chat is an async generator function."""
    from app.services.conversation.openai_provider import OpenAIConversationProvider

    provider = OpenAIConversationProvider()
    assert inspect.isasyncgenfunction(provider.stream_chat), (
        "stream_chat must be an async generator function (async def ... yield ...)"
    )


def test_conversation_config_num_ctx_default() -> None:
    """ConversationConfig.num_ctx default is 4096."""
    from app.services.conversation.config import ConversationConfig

    config = ConversationConfig()
    assert config.num_ctx == 4096


def test_conversation_package_init_importable() -> None:
    """app.services.conversation package is importable."""
    import app.services.conversation  # noqa: F401
