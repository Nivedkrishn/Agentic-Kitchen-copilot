"""
LLM Configuration Module

Supported providers:
- azure (default & recommended)
- openai
- github
- groq
"""

import os
from typing import Dict, Optional, Any, Literal
from abc import ABC, abstractmethod
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.language_models import BaseLanguageModel


# Load .env globally
load_dotenv()


# ======================================================
# Base Config
# ======================================================

class LLMConfig(ABC):
    @abstractmethod
    def create_llm(self) -> BaseLanguageModel:
        pass

    @staticmethod
    def sanitize(config: Dict[str, Any]) -> Dict[str, Any]:
        sensitive_keys = [
            "api_key",
            "openai_api_key",
            "azure_api_key",
            "github_token",
            "groq_api_key",
        ]
        for key in sensitive_keys:
            config.pop(key, None)
        return config


# ======================================================
# 🔵 AZURE OPENAI (DEFAULT)
# ======================================================

class AzureOpenAIConfig(LLMConfig):

    def __init__(self, temperature: float = 0.2, **kwargs):

        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION")

        if not all([self.api_key, self.endpoint, self.deployment, self.api_version]):
            raise ValueError(
                "Missing Azure environment variables. "
                "Ensure AZURE_OPENAI_API_KEY, "
                "AZURE_OPENAI_ENDPOINT, "
                "AZURE_OPENAI_DEPLOYMENT, "
                "AZURE_OPENAI_API_VERSION are set."
            )

        self.temperature = temperature
        self.kwargs = self.sanitize(kwargs)

    def create_llm(self) -> AzureChatOpenAI:
        return AzureChatOpenAI(
            api_key=self.api_key,
            azure_endpoint=self.endpoint,
            azure_deployment=self.deployment,
            api_version=self.api_version,
            temperature=self.temperature,
            **self.kwargs
        )


# ======================================================
# 🟢 OPENAI (Direct OpenAI API)
# ======================================================

class OpenAIConfig(LLMConfig):

    def __init__(self, temperature: float = 0.2, **kwargs):

        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment.")

        self.temperature = temperature
        self.kwargs = self.sanitize(kwargs)

    def create_llm(self) -> ChatOpenAI:
        return ChatOpenAI(
            api_key=self.api_key,
            model=self.model,
            temperature=self.temperature,
            **self.kwargs
        )


# ======================================================
# 🟣 GitHub Models
# ======================================================

class GitHubConfig(LLMConfig):

    def __init__(self, temperature: float = 0.2, **kwargs):

        self.github_token = os.getenv("GITHUB_TOKEN")
        self.model = os.getenv("GITHUB_MODEL")

        if not self.github_token or not self.model:
            raise ValueError(
                "GitHub provider selected but GITHUB_TOKEN or GITHUB_MODEL missing."
            )

        self.temperature = temperature
        self.endpoint = "https://models.github.ai/inference"
        self.kwargs = self.sanitize(kwargs)

    def create_llm(self) -> ChatOpenAI:
        return ChatOpenAI(
            model=self.model,
            base_url=self.endpoint,
            api_key=self.github_token,
            temperature=self.temperature,
            **self.kwargs
        )


# ======================================================
# 🟠 Groq
# ======================================================

class GroqConfig(LLMConfig):

    def __init__(self, temperature: float = 0.2, **kwargs):

        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL_NAME", "llama3-8b-8192")

        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment.")

        self.temperature = temperature
        self.kwargs = self.sanitize(kwargs)

    def create_llm(self) -> ChatGroq:
        return ChatGroq(
            api_key=self.api_key,
            model=self.model,
            temperature=self.temperature,
            **self.kwargs
        )


# ======================================================
# Factory
# ======================================================

def create_llm_config(
    provider: Literal["azure", "openai", "github", "groq"] = "azure",
    config_params: Optional[Dict[str, Any]] = None
) -> LLMConfig:

    config_params = config_params or {}

    if provider == "azure":
        return AzureOpenAIConfig(**config_params)

    elif provider == "openai":
        return OpenAIConfig(**config_params)

    elif provider == "github":
        return GitHubConfig(**config_params)

    elif provider == "groq":
        return GroqConfig(**config_params)

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


# ======================================================
# Getter
# ======================================================

def get_llm(
    provider: Literal["azure", "openai", "github", "groq"] = "azure",
    config_params: Optional[Dict[str, Any]] = None
) -> BaseLanguageModel:

    config = create_llm_config(provider, config_params)
    return config.create_llm()
