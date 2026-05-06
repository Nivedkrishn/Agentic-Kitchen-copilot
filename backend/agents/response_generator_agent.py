from typing import Dict, Any
from agents.base_agent import BaseAgent
from models.state import AgentState
from services.gpt_client import GPTClient


class ResponseGeneratorAgent(BaseAgent):
    """Generates final response to the user"""

    def __init__(self, gpt_client: GPTClient = None):
        self.gpt_client = gpt_client

    @property
    def name(self) -> str:
        return "response_generator_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["query"]

    # --------------------------------------------------

    async def process(self, state: AgentState) -> Dict[str, Any]:

        query = state.get("query", "").lower()
        parsed_intent = state.get("parsed_intent", {})

        primary_intent = parsed_intent.get("primary_intent", "")
        strict_inventory_mode = primary_intent == "strict_inventory_recipe"

        inventory_data = state.get("inventory_data")
        recipe_data = state.get("recipe_data")
        shopping_data = state.get("shopping_data")
        health_data = state.get("health_data")
        expiring_items = state.get("expiring_items", [])

        response_parts = []

        # ==================================================
        # 🔥 EXPIRING ITEMS SECTION
        # ==================================================

        if any(keyword in query for keyword in ["expir", "near expiry", "expire soon"]):

            if not expiring_items:
                return {
                    "response": "✅ Good news! No items are expiring within the next 1–2 days."
                }

            response_parts.append("⏰ Items nearing expiry:")

            for item in expiring_items:
                name = item.get("name")
                days_left = item.get("days_left", 0)

                if days_left <= 0:
                    status = "⚠️ Expiring today!"
                elif days_left == 1:
                    status = "⚠️ 1 day remaining"
                else:
                    status = f"{days_left} days remaining"

                response_parts.append(f"- {name} ({status})")

            return {"response": "\n".join(response_parts)}

        # ==================================================
        # 🧺 INVENTORY CHECK
        # ==================================================

        if primary_intent == "inventory_check" and inventory_data:

            try:
                available = inventory_data.available
            except AttributeError:
                available = inventory_data.get("available", [])

            if not available:
                return {"response": "Your inventory is currently empty."}

            response_parts.append("🧺 Your inventory contains:")

            for item in available:
                try:
                    response_parts.append(
                        f"- {item.name} ({item.quantity})"
                    )
                except AttributeError:
                    response_parts.append(
                        f"- {item.get('name')} ({item.get('quantity')})"
                    )

            return {"response": "\n".join(response_parts)}

        # ==================================================
        # 🍽 RECIPE SECTION
        # ==================================================

        missing_ingredients = []
        substitutions = []

        if recipe_data:

            try:
                name = recipe_data.name
                ingredients = recipe_data.ingredients
                instructions = recipe_data.instructions
                servings = recipe_data.servings
                missing_ingredients = recipe_data.missing_ingredients
                substitutions = getattr(recipe_data, "substitutions", [])
            except AttributeError:
                name = recipe_data.get("name", "")
                ingredients = recipe_data.get("ingredients", [])
                instructions = recipe_data.get("instructions", [])
                servings = recipe_data.get("servings", 0)
                missing_ingredients = recipe_data.get("missing_ingredients", [])
                substitutions = recipe_data.get("substitutions", [])

            # 🚨 Strict Mode → block if still missing
            if strict_inventory_mode and missing_ingredients:
                return {
                    "response": (
                        "❌ This recipe requires ingredients not present in your inventory.\n"
                        "Please try another dish or restock items."
                    )
                }

            if name:
                response_parts.append(f"🍽 Recipe: {name}\n")

            if ingredients:
                response_parts.append("Ingredients:")
                for ing in ingredients:
                    response_parts.append(
                        f"- {ing.get('amount', '')} {ing.get('name', '')}"
                    )

            if instructions:
                response_parts.append("\nInstructions:")
                for i, step in enumerate(instructions, 1):
                    response_parts.append(f"{i}. {step}")

            if servings:
                response_parts.append(f"\nServings: {servings}")

            # --------------------------------------------------
            # 🔄 SUBSTITUTION SECTION (Objective 3 Upgrade)
            # --------------------------------------------------

            if substitutions:
                response_parts.append("\n🔄 Suggested Substitutions:")

                for sub in substitutions:
                    response_parts.append(
                        f"- Instead of {sub['missing']}, you can use:"
                    )

                    for option in sub["substitute_with"]:
                        response_parts.append(
                            f"  • {option['name']} ({option['ratio']})"
                        )

            # --------------------------------------------------
            # 🛒 Missing ingredients (if still unresolved)
            # --------------------------------------------------

            if missing_ingredients and not substitutions:
                response_parts.append("\n⚠️ Missing Ingredients:")
                for item in missing_ingredients:
                    response_parts.append(
                        f"- {item.get('quantity', '')} {item.get('name')}"
                    )

        # ==================================================
        # 🛒 SHOPPING SECTION
        # ==================================================

        if shopping_data and not strict_inventory_mode:

            try:
                best_option = shopping_data.best_option
                total_cost = shopping_data.total_cost
            except AttributeError:
                best_option = shopping_data.get("best_option", "")
                total_cost = shopping_data.get("total_cost", 0)

            if best_option and total_cost > 0:

                response_parts.append("\n🛒 Best platform to buy missing items:")
                response_parts.append(f"- {best_option}")
                response_parts.append(f"- Total cost: ₹{total_cost}")

                if "user_approval" not in state:
                    response_parts.append(
                        "\nDo you want me to place the order? (yes/no)"
                    )
                elif state.get("user_approval") is True:
                    response_parts.append(
                        "\n✅ Order confirmed. Proceeding with purchase."
                    )
                else:
                    response_parts.append(
                        "\n❌ Order cancelled."
                    )

        # ==================================================
        # 🔄 SUBSTITUTION SECTION
        # ==================================================

        substitution_data = state.get("substitution_data")
        if substitution_data:
            response_parts.append("\n🔄 Ingredient Substitutions:")
            
            if isinstance(substitution_data, dict):
                ingredient = substitution_data.get("ingredient", "unknown")
                substitutions = substitution_data.get("substitutions", [])
                
                if ingredient != "unknown" and substitutions:
                    response_parts.append(f"Substitutions for {ingredient.title()}:")
                    for sub in substitutions:
                        if isinstance(sub, dict):
                            response_parts.append(f"\n• **{sub.get('substitute', 'N/A')}**")
                            response_parts.append(f"  - Ratio: {sub.get('ratio', 'N/A')}")
                            response_parts.append(f"  - Notes: {sub.get('notes', 'N/A')}")
                        else:
                            response_parts.append(f"• {sub}")
                else:
                    response_parts.append(str(substitution_data))

        # ==================================================
        # 🥗 HEALTH SECTION
        # ==================================================

        if health_data:

            try:
                calories = health_data.calories_per_serving
                macros = health_data.macros
            except AttributeError:
                calories = health_data.get("calories_per_serving", 0)
                macros = health_data.get("macros", {})

            if calories:
                response_parts.append("\n🥗 Nutritional Information:")
                response_parts.append(f"Calories per serving: {calories}")

                for macro, value in macros.items():
                    response_parts.append(f"- {macro}: {value}g")

        # ==================================================
        # FINAL OUTPUT
        # ==================================================

        final_response = "\n".join(response_parts).strip()

        if not final_response:
            final_response = (
                "I could not generate a meaningful response. "
                "Please rephrase your request."
            )

        return {"response": final_response}
