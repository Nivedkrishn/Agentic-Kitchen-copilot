from typing import Dict, Any
from services.gpt_client import GPTClient
import re


class IntentParser:

    def __init__(self, gpt_client: GPTClient = None):
        self.gpt_client = gpt_client

    # --------------------------------------------------
    # MAIN PARSER
    # --------------------------------------------------

    def parse_intent(self, query: str, contextual_prompt: str = None) -> Dict[str, Any]:

        query_lower = query.lower()

        # --------------------------------------------------
        # 🧠 Enhanced dietary entity extraction with context
        # --------------------------------------------------

        dietary_restriction = None
        entities = {"foods": [], "dietary_preferences": [], "allergies": []}

        # Check for dietary restrictions with context awareness
        if "diabet" in query_lower:
            dietary_restriction = "diabetes"
            entities["dietary_preferences"].append("diabetes")
        elif "vegan" in query_lower:
            dietary_restriction = "vegan"
            entities["dietary_preferences"].append("vegan")
        elif "gluten" in query_lower:
            dietary_restriction = "gluten_free"
            entities["dietary_preferences"].append("gluten_free")
        elif "low oil" in query_lower:
            dietary_restriction = "low_oil"
            entities["dietary_preferences"].append("low_oil")
        elif "weight loss" in query_lower:
            dietary_restriction = "weight_loss"
            entities["dietary_preferences"].append("weight_loss")
        elif "high protein" in query_lower:
            dietary_restriction = "high_protein"
            entities["dietary_preferences"].append("high_protein")

        # Extract food mentions
        food_patterns = [
            r'\b(tomato|potato|onion|garlic|ginger|rice|dal|chicken|fish|egg|milk|bread|cheese|butter|oil|salt|sugar|chili|turmeric|cumin|coriander)\b',
            r'\b(apple|banana|orange|mango|grapes|papaya|strawberry|blueberry)\b',
            r'\b(carrot|cabbage|spinach|broccoli|cauliflower|peas|corn|beans)\b'
        ]
        
        for pattern in food_patterns:
            matches = re.findall(pattern, query_lower)
            entities["foods"].extend(matches)

        # If contextual prompt provided, analyze it for additional insights
        if contextual_prompt:
            # Extract user preferences from context
            if "vegetarian" in contextual_prompt.lower():
                entities["dietary_preferences"].append("vegetarian")
            if "allergic" in contextual_prompt.lower():
                # Try to extract allergies from context
                allergy_matches = re.findall(r'allergic to (\w+)', contextual_prompt.lower())
                entities["allergies"].extend(allergy_matches)

        # ==================================================
        # 🔥 0️⃣ INVENTORY INSERT / UPDATE
        # ==================================================

        quantity_pattern = r"\d+\.?\d*\s*(kg|g|litres?|liters?|ltr|l|ml|pieces?|pcs)?"
        has_quantity = re.search(quantity_pattern, query_lower)

        insert_keywords = ["add", "added", "bought", "purchase", "purchased", "insert", "store"]

        if has_quantity and any(word in query_lower for word in insert_keywords):
            return {
                "primary_intent": "inventory_update",
                "secondary_intents": [],
                "entities": entities,
                "required_agents": ["inventory_agent"],
                "strict_inventory": False,
                "reasoning": "User adding or updating inventory"
            }

        # ==================================================
        # 🔥 1️⃣ INGREDIENT SUBSTITUTION (NEW)
        # ==================================================

        substitution_keywords = [
            "replace", "replacement", "substitute", "substitution",
            "alternative", "instead of", "swap", "substitutes",
            "substituting", "use instead", "alternative for"
        ]

        # Check for substitution patterns
        if any(word in query_lower for word in substitution_keywords):
            # Extract ingredient to substitute
            ingredient_to_substitute = None
            common_ingredients = ["eggs", "butter", "milk", "flour", "sugar", "oil", "cheese", "yogurt"]
            
            for ingredient in common_ingredients:
                if ingredient in query_lower:
                    ingredient_to_substitute = ingredient
                    break
            
            # Generate immediate substitution response
            if ingredient_to_substitute == "eggs":
                substitution_response = """🔄 **Substitutions for Eggs in Cake:**

1. **Flaxseed Eggs** (Best for baking)
   - Ratio: 1 tbsp ground flaxseed + 3 tbsp water per egg
   - Mix and let sit for 5 minutes before using

2. **Mashed Banana** (Adds moisture & sweetness)
   - Ratio: 1/4 ripe mashed banana per egg
   - Good for muffins and quick breads

3. **Applesauce** (Moist & fat-free)
   - Ratio: 1/4 cup unsweetened applesauce per egg
   - Reduces fat content in cakes

4. **Vinegar + Baking Soda** (Chemical leavening)
   - Ratio: 1 tbsp white vinegar + 1 tsp baking soda per egg
   - Mix together just before adding to batter

5. **Commercial Egg Replacer**
   - Follow package directions
   - Specifically designed for baking

💡 **For Cakes Specifically:** Flaxseed eggs or applesauce work best as they maintain moisture and texture."""
            
            elif ingredient_to_substitute:
                substitution_response = f"🔄 **Substitutions for {ingredient_to_substitute.title()}:**\n\nPlease specify what you're making (cake, bread, etc.) for the best substitution recommendations. Different substitutes work better for different recipes!"
            
            else:
                substitution_response = """🔄 **Ingredient Substitutions:**

Please specify which ingredient you need to substitute. I can help with alternatives for:
- Eggs
- Butter
- Milk
- Flour
- Sugar
- Oil
- And many more!

Just tell me what ingredient you need to replace and what you're making."""
            
            return {
                "primary_intent": "ingredient_substitution",
                "secondary_intents": [],
                "entities": entities,
                "required_agents": [],  # No agents needed - direct response
                "strict_inventory": False,
                "reasoning": "User requesting ingredient substitution",
                "direct_response": substitution_response
            }

        # ==================================================
        # 2️⃣ EXPIRY QUERIES
        # ==================================================

        if any(word in query_lower for word in ["expir", "near expiry", "expire soon"]):
            return {
                "primary_intent": "expiry_check",
                "secondary_intents": [],
                "entities": entities,
                "required_agents": ["inventory_agent"],
                "strict_inventory": False,
                "reasoning": "User is asking about expiring items"
            }

        # ==================================================
        # 3️⃣ STRICT INVENTORY MODE
        # ==================================================

        if any(word in query_lower for word in [
            "only use", "strictly use", "use only", "use what i have"
        ]):
            return {
                "primary_intent": "recipe_generation",
                "secondary_intents": [],
                "entities": {
                    "dish": None,
                    "ingredients": [],
                    "dietary_restrictions": dietary_restriction
                },
                "required_agents": ["inventory_agent", "recipe_agent"],
                "strict_inventory": True,
                "reasoning": "User explicitly requested strict inventory usage"
            }

        # ==================================================
        # 4️⃣ MISSING INGREDIENT → ADAPTIVE FLOW
        # ==================================================

        if any(word in query_lower for word in [
            "don't have", "do not have", "missing", "lack"
        ]):
            return {
                "primary_intent": "adaptive_recipe",
                "secondary_intents": ["missing_ingredient"],
                "entities": {
                    "dish": None,
                    "ingredients": [],
                    "dietary_restrictions": dietary_restriction
                },
                "required_agents": [
                    "inventory_agent",
                    "recipe_agent",
                    "shopping_agent"
                ],
                "strict_inventory": False,
                "reasoning": "User lacks ingredients; allow substitution or shopping"
            }

        # ==================================================
        # 🔥 5️⃣ RECIPE REQUEST
        # ==================================================

        recipe_keywords = ["dish", "recipe", "cook", "make", "suggest"]

        if any(word in query_lower for word in recipe_keywords):
            return {
                "primary_intent": "recipe_generation",
                "secondary_intents": [],
                "entities": {
                    "dish": None,
                    "ingredients": [],
                    "dietary_restrictions": dietary_restriction
                },
                "required_agents": ["inventory_agent", "recipe_agent"],
                "strict_inventory": False,
                "reasoning": "User requesting recipe suggestion"
            }

        # ==================================================
        # 6️⃣ PURE INVENTORY CHECK
        # ==================================================

        if (
            any(word in query_lower for word in ["inventory", "what do i have"])
            and not any(word in query_lower for word in recipe_keywords)
        ):
            return {
                "primary_intent": "inventory_check",
                "secondary_intents": [],
                "entities": {"dish": None, "ingredients": [], "dietary_restrictions": None},
                "required_agents": ["inventory_agent"],
                "strict_inventory": False,
                "reasoning": "Pure inventory related query"
            }

        # ==================================================
        # 7️⃣ SHOPPING ONLY
        # ==================================================

        if any(word in query_lower for word in [
            "price", "buy", "order", "where can i get"
        ]):
            return {
                "primary_intent": "shopping_comparison",
                "secondary_intents": [],
                "entities": {"dish": None, "ingredients": [], "dietary_restrictions": None},
                "required_agents": ["shopping_agent"],
                "strict_inventory": False,
                "reasoning": "Shopping related query"
            }

        # ==================================================
        # DEFAULT → SMART RECIPE FLOW
        # ==================================================

        return {
            "primary_intent": "recipe_generation",
            "secondary_intents": [],
            "entities": {
                "dish": None,
                "ingredients": [],
                "dietary_restrictions": dietary_restriction
            },
            "required_agents": ["inventory_agent", "recipe_agent"],
            "strict_inventory": False,
            "reasoning": "Default recipe generation flow"
        }
