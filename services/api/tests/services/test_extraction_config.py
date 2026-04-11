from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.services.extraction.config import ExtractionConfig, load_extraction_config


def test_missing_config_uses_local_ollama_defaults(tmp_path: Path) -> None:
    config = load_extraction_config(tmp_path / "missing.json")

    assert config.provider == "ollama"
    assert config.model
    assert config.base_url.startswith("http://")


def test_paid_provider_requires_explicit_opt_in(tmp_path: Path) -> None:
    config_path = tmp_path / "extraction.json"
    config_path.write_text(
        json.dumps(
            {
                "provider": "openai",
                "model": "gpt-5-mini",
                "apiKeyEnv": "OPENAI_API_KEY",
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValidationError):
        load_extraction_config(config_path)


def test_paid_provider_can_be_enabled_explicitly(tmp_path: Path) -> None:
    config_path = tmp_path / "extraction.json"
    config_path.write_text(
        json.dumps(
            {
                "provider": "anthropic",
                "model": "claude-sonnet-4-5",
                "apiKeyEnv": "ANTHROPIC_API_KEY",
                "allowPaidProvider": True,
            }
        ),
        encoding="utf-8",
    )

    config = load_extraction_config(config_path)

    assert config == ExtractionConfig(
        provider="anthropic",
        model="claude-sonnet-4-5",
        apiKeyEnv="ANTHROPIC_API_KEY",
        allowPaidProvider=True,
    )
