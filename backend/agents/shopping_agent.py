from typing import Dict, Any
from agents.base_agent import BaseAgent
from models.state import AgentState, ShoppingData
from services.gpt_client import GPTClient
from agents.shopping_service.agent.price_compare_agent import create_price_comparison_agent
from config import settings


class ShoppingAgent(BaseAgent):
    """Agent for comparing prices across shopping platforms"""

    def __init__(self, gpt_client: GPTClient = None, google_api_key: str = ""):
        self.gpt_client = gpt_client
        self.price_agent = create_price_comparison_agent(settings.GOOGLE_API_KEY)

        self.system_message = """
        You are a smart price comparison assistant.

        Extract ONLY:
        - best_option (cheapest platform name)
        - total_cost (numeric INR value)

        Return STRICT JSON only.
        """

        self.output_schema = {
            "type": "object",
            "properties": {
                "best_option": {"type": "string"},
                "total_cost": {"type": "number"}
            }
        }

    # --------------------------------------------------

    @property
    def name(self) -> str:
        return "shopping_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["recipe_data"]

    # --------------------------------------------------

    async def process(self, state: AgentState) -> Dict[str, Any]:

        recipe_data = state.get("recipe_data")
        missing_ingredients = []

        # --------------------------------------------
        # Extract missing ingredients properly
        # --------------------------------------------
        if recipe_data:
            try:
                # If Pydantic model
                missing_ingredients = recipe_data.missing_ingredients
            except Exception:
                # If dict
                missing_ingredients = recipe_data.get("missing_ingredients", [])

        # If nothing missing → no shopping needed
        if not missing_ingredients:
            return {
                "shopping_data": ShoppingData(
                    best_option="",
                    total_cost=0
                )
            }

        # --------------------------------------------
        # Build ingredient list
        # --------------------------------------------
        ingredients_list = ", ".join(
            [
                f"{item.get('amount', '')} {item.get('name', '')}"
                for item in missing_ingredients
            ]
        )

        try:
            # Step 1: Scraper
            result_str = await self.price_agent.run(
                f"Compare prices for: {ingredients_list}"
            )

            # Step 2: Extract cheapest option via GPT
            if self.gpt_client:

                try:
                    shopping_json = await self.gpt_client.generate_structured_output(
                        prompt=result_str,
                        system_message=self.system_message,
                        output_schema=self.output_schema
                    )

                    # Handle nested response structure
                    if isinstance(shopping_json, dict) and 'final' in shopping_json:
                        final_data = shopping_json['final']
                        shopping_data = ShoppingData(
                            best_option=final_data.get('best_option', ''),
                            total_cost=final_data.get('total_cost', 0)
                        )
                    else:
                        # Direct response
                        shopping_data = ShoppingData(
                            best_option=shopping_json.get('best_option', ''),
                            total_cost=shopping_json.get('total_cost', 0)
                        )

                    return {"shopping_data": shopping_data}

                except Exception as gpt_error:
                    print(f"❌ Shopping GPT failed: {gpt_error}")
                    # Fallback: return basic shopping data without structured extraction
                    shopping_data = ShoppingData(
                        best_option="Multiple platforms available",
                        total_cost=0
                    )
                    return {"shopping_data": shopping_data}

            # If GPT unavailable
            shopping_data = ShoppingData(
                best_option="Shopping comparison unavailable",
                total_cost=0
            )
            return {"shopping_data": shopping_data}

        except Exception as scraper_error:
            print(f"❌ Shopping scraper failed: {scraper_error}")
            # Fallback: return basic shopping data
            shopping_data = ShoppingData(
                best_option="Shopping comparison temporarily unavailable",
                total_cost=0
            )
            return {"shopping_data": shopping_data}

        except Exception as e:
            return {"error": f"Shopping agent failed: {str(e)}"}
