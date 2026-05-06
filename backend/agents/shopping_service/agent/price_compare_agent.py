import logging
from typing import Optional, List

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage,
)

from langchain_google_genai import ChatGoogleGenerativeAI

from agents.shopping_service.tools.quickcompare_tool import quickcompare_scraper
from agents.shopping_service.agent.price_compare_agent_prompt import (
    PRICE_COMPARE_SYSTEM_PROMPT,
)
from config import settings

# -------------------------------------------------------------------
# Logging setup
# -------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------------------------------------------------------------------
# MODERN, SUPPORTED AGENT (LangChain 0.3+)
# -------------------------------------------------------------------

class ManualPriceComparisonAgent:
    """
    Modern price comparison agent using direct tool-calling.
    This is compatible with the latest LangChain versions.
    """

    def __init__(self, google_api_key: str, model_name: str = "gemini-2.0-flash"):
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.3,
            google_api_key=settings.GOOGLE_API_KEY,
        )

        self.tools = [quickcompare_scraper]
        self.tools_dict = {tool.name: tool for tool in self.tools}

    async def run(self, question: str) -> Optional[str]:
        try:
            logger.info(f"Processing price comparison query: {question}")

            # Initial messages
            messages: List[BaseMessage] = [
                SystemMessage(content=PRICE_COMPARE_SYSTEM_PROMPT),
                HumanMessage(content=question),
            ]

            # Bind tools to LLM
            llm_with_tools = self.llm.bind_tools(self.tools)

            # First LLM call
            response: AIMessage = await llm_with_tools.ainvoke(messages)
            messages.append(response)

            # If tools were requested
            if hasattr(response, "tool_calls") and response.tool_calls:
                logger.info(f"Detected {len(response.tool_calls)} tool call(s)")

                for tool_call in response.tool_calls:
                    tool_name = tool_call["name"]
                    tool_args = tool_call["args"]

                    if tool_name in self.tools_dict:
                        logger.info(
                            f"Executing tool '{tool_name}' with args: {tool_args}"
                        )
                        tool_result = await self.tools_dict[tool_name].ainvoke(
                            tool_args
                        )

                        messages.append(
                            ToolMessage(
                                content=str(tool_result),
                                tool_call_id=tool_call["id"],
                            )
                        )

                # Second LLM call after tool execution
                final_response: AIMessage = await self.llm.ainvoke(messages)
                return final_response.content

            # No tool calls → direct response
            return response.content

        except Exception as e:
            logger.error(
                f"Error during price comparison execution: {e}", exc_info=True
            )
            return (
                "I encountered an error while comparing prices. "
                "Please try again with a different query."
            )


# -------------------------------------------------------------------
# FACTORY FUNCTION (UNCHANGED API)
# -------------------------------------------------------------------

def create_price_comparison_agent(
    google_api_key: str,
    model_name: str = "gemini-2.0-flash",
    use_manual: bool = False,
):
    """
    Factory function used by ShoppingAgent.
    Always returns the modern, supported agent.
    """
    return ManualPriceComparisonAgent(google_api_key, model_name)
