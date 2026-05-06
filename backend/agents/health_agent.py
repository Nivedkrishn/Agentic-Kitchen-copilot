# agents/health_agent.py

from typing import Dict, Any
from agents.base_agent import BaseAgent
from models.state import AgentState
from services.gpt_client import GPTClient


class HealthAgent(BaseAgent):
    """
    Intelligent Health & Nutrition Agent

    - Calculates nutrition breakdown
    - Suggests healthier adaptations
    - Adapts for diabetes / weight loss / muscle gain
    """

    def __init__(self, gpt_client: GPTClient = None):
        self.gpt_client = gpt_client

    @property
    def name(self) -> str:
        return "health_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["recipe_data"]

    async def process(self, state: AgentState) -> Dict[str, Any]:

        recipe_data = state.get("recipe_data", {})
        query = state.get("query", "").lower()

        if not recipe_data:
            return {"error": "No recipe available for health analysis."}

        ingredients = recipe_data.get("ingredients", [])
        dish_name = recipe_data.get("name", "the dish")

        # --------------------------------------------------
        # 🎯 Detect user goal
        # --------------------------------------------------

        health_goal = None

        if "diabet" in query:
            health_goal = "diabetes"
        elif "weight loss" in query or "lose weight" in query:
            health_goal = "weight_loss"
        elif "muscle" in query or "high protein" in query:
            health_goal = "muscle_gain"
        elif "low carb" in query:
            health_goal = "low_carb"

        # --------------------------------------------------
        # 🧠 Build LLM prompt
        # --------------------------------------------------

        prompt = f"""
        Analyze this recipe:

        Dish: {dish_name}
        Ingredients: {ingredients}

        Provide:
        1. Estimated calories per serving
        2. Macros: protein, carbs, fat (grams)
        3. Healthiness rating (1-10)
        4. Suggest a healthier version

        If health goal is specified ({health_goal}), adapt accordingly.

        Return STRICT JSON:
        {{
            "calories_per_serving": number,
            "macros": {{
                "protein": number,
                "carbs": number,
                "fat": number
            }},
            "health_rating": number,
            "health_suggestions": string
        }}
        """

        try:
            result = await self.gpt_client.generate_structured_output(
                prompt=prompt,
                system_message="You are a certified nutritionist AI.",
                output_schema={
                    "type": "object",
                    "properties": {
                        "calories_per_serving": {"type": "number"},
                        "macros": {
                            "type": "object",
                            "properties": {
                                "protein": {"type": "number"},
                                "carbs": {"type": "number"},
                                "fat": {"type": "number"},
                            },
                        },
                        "health_rating": {"type": "number"},
                        "health_suggestions": {"type": "string"},
                    },
                },
            )

            return {"health_data": result}

        except Exception as e:
            return {"error": f"Health analysis failed: {str(e)}"}
