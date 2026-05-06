import json
import logging
from typing import Dict, Any, Optional

from openai import AzureOpenAI, APIError, APIConnectionError, RateLimitError
from config import settings

# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GPTClient:
    """Robust Azure OpenAI client with timeout + retries"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        api_version: Optional[str] = None,
        deployment: Optional[str] = None,
    ):
        self.api_key = api_key or settings.AZURE_OPENAI_API_KEY
        self.endpoint = endpoint or settings.AZURE_OPENAI_ENDPOINT
        self.api_version = api_version or settings.AZURE_OPENAI_API_VERSION
        self.deployment = deployment or settings.AZURE_OPENAI_DEPLOYMENT

        print("AZURE KEY:", self.api_key)
        print("AZURE ENDPOINT:", self.endpoint)
        print("AZURE DEPLOYMENT:", self.deployment)
        print("AZURE API VERSION:", self.api_version)


        if not self.api_key:
            raise ValueError("AZURE_OPENAI_API_KEY is missing")
        if not self.endpoint:
            raise ValueError("AZURE_OPENAI_ENDPOINT is missing")
        if not self.deployment:
            raise ValueError("AZURE_OPENAI_DEPLOYMENT is missing")

        logger.info(f"Initializing Azure OpenAI client → deployment={self.deployment}")

        # ✅ CRITICAL FIXES HERE
        self.client = AzureOpenAI(
            api_key=self.api_key,
            api_version=self.api_version,
            azure_endpoint=self.endpoint,
            timeout=120,        # 🔥 allows Azure cold start
            max_retries=3,      # 🔁 transient failure safety
        )

        logger.info("Azure OpenAI client ready")

    # --------------------------------------------------
    # Text completion
    # --------------------------------------------------

    async def generate_completion(
        self,
        prompt: str,
        system_message: str = "You are a helpful assistant.",
        temperature: float | None = None,
    ) -> str:

        temperature = (
            temperature
            if temperature is not None
            else settings.OPENAI_TEMPERATURE
        )

        logger.info("Sending request to Azure OpenAI")
        logger.debug(f"Prompt preview: {prompt[:100]}")

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
            )

            content = response.choices[0].message.content
            logger.info("Azure OpenAI response received")
            return content

        except RateLimitError as e:
            logger.error("Azure OpenAI RATE LIMIT", exc_info=True)
            raise RuntimeError("Azure OpenAI rate limit exceeded") from e

        except APIConnectionError as e:
            logger.error("Azure OpenAI CONNECTION ERROR", exc_info=True)
            raise RuntimeError("Azure OpenAI connection failed") from e

        except APIError as e:
            logger.error("Azure OpenAI API ERROR", exc_info=True)
            raise RuntimeError(f"Azure OpenAI API error: {e}") from e

        except Exception as e:
            logger.error("Unexpected Azure OpenAI error", exc_info=True)
            raise RuntimeError(f"Unexpected Azure OpenAI error: {e}") from e

    # --------------------------------------------------
    # Structured JSON output
    # --------------------------------------------------

    async def generate_structured_output(
        self,
        prompt: str,
        system_message: str,
        output_schema: Dict[str, Any],
        temperature: float | None = None,
    ) -> Dict[str, Any]:

        temperature = (
            temperature
            if temperature is not None
            else settings.OPENAI_TEMPERATURE
        )

        full_system_message = (
            system_message
            + "\n\nReturn ONLY valid JSON matching this schema:\n"
            + json.dumps(output_schema)
        )

        logger.info("Sending structured output request to Azure OpenAI")

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": full_system_message},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                response_format={"type": "json_object"},
            )

            raw = response.choices[0].message.content
            return json.loads(raw)

        except json.JSONDecodeError as e:
            logger.error("JSON PARSE ERROR", exc_info=True)
            raise RuntimeError("Azure returned invalid JSON") from e

        except Exception as e:
            logger.error("Structured output failed", exc_info=True)
            raise RuntimeError(f"Structured output failed: {e}") from e
