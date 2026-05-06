"""
Health Diet Agent Module (MODERNIZED)

Compatible with LangChain 0.3+
Uses direct tool-calling instead of deprecated AgentExecutor.
"""

import re
import json
from typing import Dict, List, Any, Optional

from langchain_core.messages import (
    BaseMessage,
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage,
)

from agents.health_diet_agent.llm_config import get_llm
from agents.health_diet_agent.utils.logger import setup_logger
from agents.health_diet_agent.tools import create_nutrition_search_tools

from models.state import (
    MacroNutrient,
    IngredientNutrition,
    RecipeNutrition,
    NutritionRecord,
)

import agents.health_diet_agent.db as db


# -------------------------------------------------------------------
# System prompt
# -------------------------------------------------------------------

NUTRITION_SYSTEM_PROMPT = """
You are a specialized nutrition assistant that provides accurate macronutrient information
for food items, ingredients, and recipes.

Your responsibilities:
1. Analyze user questions about nutrition facts for specific foods or recipes
2. Use search tools to gather accurate nutritional data
3. Interpret and summarize search results into structured macronutrient breakdowns
4. Present nutrition information in a helpful, easy-to-understand format
5. When analyzing recipes, consider the cooking methods and how they affect nutrition
6. Provide per-serving information when applicable
7. ALWAYS cite your sources for nutrition information
"""


# -------------------------------------------------------------------
# Health Diet Agent (MODERN)
# -------------------------------------------------------------------

class HealthDietAgent:
    """
    Modern Health Diet Agent using direct tool calling.
    Fully compatible with latest LangChain.
    """

    def __init__(
        self,
        llm_provider: str = "openai",
        llm_config: Optional[Dict[str, Any]] = None,
        temperature: float = 0.1,
        enable_db: bool = True,
    ):
        self.logger = setup_logger(__name__)
        self.logger.info(f"Initializing HealthDietAgent with provider={llm_provider}")

        config = llm_config or {}
        if "temperature" not in config:
            config["temperature"] = temperature

        # Initialize LLM
        self.llm = get_llm(llm_provider, config)

        # Initialize tools
        self.tools = create_nutrition_search_tools()
        self.tools_dict = {tool.name: tool for tool in self.tools}

        # DB
        self.enable_db = enable_db
        if self.enable_db:
            db.init_db()

        self.conversation_history: List[Dict[str, str]] = []

    # -------------------------------------------------------------------
    # MAIN ENTRY
    # -------------------------------------------------------------------

    def analyze_nutrition(self, user_query: str) -> Dict[str, Any]:
        self.logger.info(f"Analyzing nutrition query: {user_query}")

        try:
            messages: List[BaseMessage] = [
                SystemMessage(content=NUTRITION_SYSTEM_PROMPT),
                HumanMessage(content=user_query),
            ]

            llm_with_tools = self.llm.bind_tools(self.tools)

            # First LLM call
            response: AIMessage = llm_with_tools.invoke(messages)
            messages.append(response)

            # Tool calls
            if hasattr(response, "tool_calls") and response.tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call["name"]
                    tool_args = tool_call["args"]

                    if tool_name in self.tools_dict:
                        tool_result = self.tools_dict[tool_name].invoke(tool_args)
                        messages.append(
                            ToolMessage(
                                content=str(tool_result),
                                tool_call_id=tool_call["id"],
                            )
                        )

                # Second LLM call after tools
                final_response: AIMessage = self.llm.invoke(messages)
                analysis_text = final_response.content
            else:
                analysis_text = response.content

            analysis_result = {
                "success": True,
                "analysis": analysis_text,
            }

            macros = self.extract_macros(analysis_result)

            record_id = None
            if macros and self.enable_db:
                record_id = self.save_to_db(user_query, analysis_result, macros)

            analysis_result["macros"] = macros
            analysis_result["record_id"] = record_id

            return analysis_result

        except Exception as e:
            self.logger.error(f"Nutrition analysis failed: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "query": user_query,
                "macros": None,
                "record_id": None,
            }

    # -------------------------------------------------------------------
    # MACRO EXTRACTION
    # -------------------------------------------------------------------

    def extract_macros(self, analysis_result: Dict[str, Any]) -> Optional[MacroNutrient]:
        try:
            extraction_prompt = f"""
Extract precise macronutrient values from the text below.

{analysis_result['analysis']}

Return ONLY valid JSON with:
calories, protein, carbohydrates, fat, fiber, sugar, sodium
"""

            messages = [
                SystemMessage(content="You extract structured nutrition data."),
                HumanMessage(content=extraction_prompt),
            ]

            response = self.llm.invoke(messages)

            json_match = re.search(r"\{.*\}", response.content, re.DOTALL)
            if not json_match:
                return None

            data = json.loads(json_match.group())
            return MacroNutrient(**data)

        except Exception as e:
            self.logger.error(f"Macro extraction failed: {e}")
            return None

    # -------------------------------------------------------------------
    # DB HELPERS (UNCHANGED LOGIC)
    # -------------------------------------------------------------------

    def save_to_db(
        self,
        user_query: str,
        analysis_result: Dict[str, Any],
        macros: MacroNutrient,
    ) -> Optional[int]:
        try:
            return db.save_nutrition_inquiry(
                query_text=user_query,
                query_type="nutrition",
                macros=macros,
                raw_analysis=analysis_result,
                user_id="anonymous",
            )
        except Exception as e:
            self.logger.error(f"DB save failed: {e}")
            return None

    def get_nutrition_history(
        self, user_id: str = "anonymous", limit: int = 10
    ) -> List[NutritionRecord]:
        return db.get_nutrition_history(user_id, limit)

    def get_macro_trends(
        self, user_id: str = "anonymous", days: int = 30
    ) -> Dict[str, Any]:
        return db.get_macro_trends(user_id, days)

    def delete_nutrition_record(self, record_id: int) -> bool:
        return db.delete_nutrition_record(record_id)

    # -------------------------------------------------------------------
    # ROUTER SUPPORT
    # -------------------------------------------------------------------

    def get_agent_info(self) -> Dict[str, Any]:
        return {
            "name": "NutritionAgent",
            "description": "Nutrition analysis for recipes and ingredients",
            "capabilities": [
                "Recipe nutrition analysis",
                "Ingredient macro breakdown",
                "Per-serving calculations",
                "Nutrition history tracking",
            ],
        }

    def can_handle_query(self, query: str) -> bool:
        keywords = [
            "nutrition",
            "calories",
            "protein",
            "carbs",
            "fat",
            "diet",
            "recipe",
            "ingredient",
        ]
        q = query.lower()
        return any(k in q for k in keywords)

    def set_context(self, context_str: str) -> None:
        self.conversation_history.append(
            {"role": "system", "content": context_str}
        )

    def get_conversation_history(self) -> List[Dict[str, str]]:
        return self.conversation_history

    def clear_memory(self) -> None:
        self.conversation_history = []
