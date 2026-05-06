"""
LLM Configuration Module (Azure Version)

Supported providers:
- azure
- groq
"""

import os
from typing import Dict, Optional, Any, Literal
from langchain_openai import AzureChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.language_models import BaseLanguageModel
from abc import ABC, abstractmethod
from dotenv import load_dotenv

load_dotenv()


# =========================================================
# Base Config
# =========================================================

class LLMConfig(ABC):

    @abstractmethod
    def create_llm(self) -> BaseLanguageModel:
        pass


# =========================================================
# Azure OpenAI Config
# =========================================================

class AzureConfig(LLMConfig):

    def __init__(
        self,
        temperature: float = 0.2,
        **kwargs
    ):

        self.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION")
        self.deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

        if not all([self.api_key, self.endpoint, self.api_version, self.deployment]):
            raise ValueError(
                "Azure OpenAI configuration missing. "
                "Ensure AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, "
                "AZURE_OPENAI_API_VERSION, AZURE_OPENAI_DEPLOYMENT are set."
            )

        self.temperature = temperature
        self.kwargs = kwargs

    def create_llm(self) -> AzureChatOpenAI:

        return AzureChatOpenAI(
            azure_deployment=self.deployment,
            azure_endpoint=self.endpoint,
            api_key=self.api_key,
            api_version=self.api_version,
            temperature=self.temperature,
            **self.kwargs
        )


# =========================================================
# Groq Config (Optional)
# =========================================================

class GroqConfig(LLMConfig):

    def __init__(self, temperature: float = 0.2, **kwargs):

        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("Set GROQ_API_KEY in environment.")

        self.model_name = os.getenv("GROQ_MODEL_NAME", "llama3-8b-8192")
        self.temperature = temperature
        self.kwargs = kwargs

    def create_llm(self) -> ChatGroq:

        return ChatGroq(
            api_key=self.api_key,
            model=self.model_name,
            temperature=self.temperature,
            **self.kwargs
        )


# =========================================================
# Factory
# =========================================================

def create_llm_config(
    provider: Literal["azure", "groq"],
    config_params: Optional[Dict[str, Any]] = None
) -> LLMConfig:

    config_params = config_params or {}

    if provider == "azure":
        return AzureConfig(**config_params)

    elif provider == "groq":
        return GroqConfig(**config_params)

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


def get_llm(
    provider: Literal["azure", "groq"],
    config_params: Optional[Dict[str, Any]] = None
) -> BaseLanguageModel:

    config = create_llm_config(provider, config_params)
    return config.create_llm()
