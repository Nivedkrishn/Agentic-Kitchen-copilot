from typing import Dict, Any
from agents.base_agent import BaseAgent
from models.state import AgentState
from services.gpt_client import GPTClient


class SubstitutionAgent(BaseAgent):
    """Agent for providing ingredient substitutions"""

    def __init__(self, gpt_client: GPTClient = None):
        self.gpt_client = gpt_client

    @property
    def name(self) -> str:
        return "substitution_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["query"]

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Process substitution request and provide alternatives"""
        
        query = state.get("query", "").lower()
        
        # Common ingredient substitutions database
        substitution_map = {
            "eggs": [
                {"substitute": "Flaxseed eggs", "ratio": "1 tbsp ground flaxseed + 3 tbsp water per egg", "notes": "Good for baking, adds moisture"},
                {"substitute": "Mashed banana", "ratio": "1/4 banana per egg", "notes": "Adds sweetness, good for cakes and muffins"},
                {"substitute": "Applesauce", "ratio": "1/4 cup per egg", "notes": "Good for baking, reduces fat"},
                {"substitute": "Yogurt", "ratio": "1/4 cup per egg", "notes": "Adds moisture and tang"},
                {"substitute": "Vinegar + baking soda", "ratio": "1 tbsp vinegar + 1 tsp baking soda per egg", "notes": "Good for cakes, helps with leavening"},
                {"substitute": "Commercial egg replacer", "ratio": "Follow package instructions", "notes": "Specifically designed for baking"}
            ],
            "butter": [
                {"substitute": "Coconut oil", "ratio": "1:1", "notes": "Good for baking, adds slight coconut flavor"},
                {"substitute": "Olive oil", "ratio": "3/4 amount of butter", "notes": "Good for savory dishes"},
                {"substitute": "Applesauce", "ratio": "1/2 amount of butter", "notes": "Good for baking, reduces fat"},
                {"substitute": "Greek yogurt", "ratio": "1/2 amount of butter", "notes": "Adds moisture and tang"}
            ],
            "milk": [
                {"substitute": "Almond milk", "ratio": "1:1", "notes": "Good for baking, nutty flavor"},
                {"substitute": "Soy milk", "ratio": "1:1", "notes": "Good for baking, high protein"},
                {"substitute": "Coconut milk", "ratio": "1:1", "notes": "Rich, good for curries and desserts"},
                {"substitute": "Oat milk", "ratio": "1:1", "notes": "Creamy, good for coffee and baking"},
                {"substitute": "Water + vinegar", "ratio": "1 cup water + 1 tbsp vinegar", "notes": "Buttermilk substitute"}
            ],
            "flour": [
                {"substitute": "Almond flour", "ratio": "1:1", "notes": "Gluten-free, denser texture"},
                {"substitute": "Coconut flour", "ratio": "1/4 amount + extra liquid", "notes": "Gluten-free, very absorbent"},
                {"substitute": "Oat flour", "ratio": "1:1", "notes": "Whole grain, good texture"},
                {"substitute": "Whole wheat flour", "ratio": "1:1", "notes": "More nutrients, denser texture"}
            ],
            "sugar": [
                {"substitute": "Honey", "ratio": "3/4 amount + reduce liquid", "notes": "Natural sweeter, adds moisture"},
                {"substitute": "Maple syrup", "ratio": "3/4 amount + reduce liquid", "notes": "Natural sweetener, distinct flavor"},
                {"substitute": "Stevia", "ratio": "Follow package instructions", "notes": "Zero calorie, very sweet"},
                {"substitute": "Dates", "ratio": "1 cup dates = 1 cup sugar", "notes": "Natural sweetener, adds fiber"}
            ]
        }

        # Extract ingredient to substitute from query
        ingredient_to_substitute = None
        for ingredient in substitution_map.keys():
            if ingredient in query:
                ingredient_to_substitute = ingredient
                break

        if not ingredient_to_substitute:
            # Try to extract ingredient using GPT if available
            if self.gpt_client:
                try:
                    extraction_prompt = f"""
                    Extract the ingredient that needs substitution from this query: "{query}"
                    Return only the ingredient name (lowercase, singular if possible).
                    """
                    
                    response = await self.gpt_client.generate_response(
                        prompt=extraction_prompt,
                        max_tokens=50
                    )
                    ingredient_to_substitute = response.strip().lower()
                    
                    # Check if it's in our substitution map
                    if ingredient_to_substitute not in substitution_map:
                        ingredient_to_substitute = None
                        
                except Exception:
                    ingredient_to_substitute = None

        if not ingredient_to_substitute:
            return {
                "substitution_data": {
                    "ingredient": "unknown",
                    "substitutions": [
                        {
                            "substitute": "Please specify the ingredient you want to substitute",
                            "ratio": "N/A",
                            "notes": "Be more specific about which ingredient you need alternatives for"
                        }
                    ]
                }
            }

        # Get substitutions for the identified ingredient
        substitutions = substitution_map.get(ingredient_to_substitute, [])

        # Format response
        response_text = f"🔄 Substitutions for {ingredient_to_substitute.title()}:\n\n"
        
        for i, sub in enumerate(substitutions, 1):
            response_text += f"{i}. **{sub['substitute']}**\n"
            response_text += f"   - Ratio: {sub['ratio']}\n"
            response_text += f"   - Notes: {sub['notes']}\n\n"

        # Add general tips
        response_text += "💡 **General Tips:**\n"
        response_text += "- Always consider the recipe type when choosing substitutes\n"
        response_text += "- Some substitutions may affect texture and taste\n"
        response_text += "- For baking, precise measurements are more important\n"
        response_text += "- Consider dietary restrictions and allergies when choosing alternatives"

        return {
            "substitution_data": {
                "ingredient": ingredient_to_substitute,
                "substitutions": substitutions
            },
            "response": response_text
        }
