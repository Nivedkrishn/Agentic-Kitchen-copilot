from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.state import AgentState
from agents.receipe_service.dish_suggester import suggest_dish
from agents.receipe_service.substitution_engine import suggest_substitutions
import json
import re


class RecipeAgent(BaseAgent):
    """Inventory-aware, expiry-prioritized & substitution-enabled Recipe Agent"""

    @property
    def name(self) -> str:
        return "recipe_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["query"]

    async def process(self, state: AgentState) -> Dict[str, Any]:

        query = state.get("query", "")
        query_lower = query.lower()

        strict_mode = state.get("strict_inventory", False)
        intent = state.get("parsed_intent", {}).get("primary_intent")

        inventory_data = state.get("inventory_data")
        state_urgent_items = state.get("urgent_items", [])

        available_items: List[str] = []
        urgent_items: List[str] = []

        # --------------------------------------------------
        # 🔍 Extract inventory safely
        # --------------------------------------------------

        if inventory_data:
            try:
                if isinstance(inventory_data, dict):
                    items = inventory_data.get("available", [])
                else:
                    items = inventory_data.available

                for item in items:
                    name = (
                        item.get("name", "").lower()
                        if isinstance(item, dict)
                        else getattr(item, "name", "").lower()
                    )

                    if name:
                        available_items.append(name)

                        is_urgent = (
                            item.get("urgent")
                            if isinstance(item, dict)
                            else getattr(item, "urgent", False)
                        )

                        if is_urgent:
                            urgent_items.append(name)

            except Exception:
                available_items = []
                urgent_items = []

        # merge urgent items
        for item in state_urgent_items:
            name = item.get("name", "").lower()
            if name and name not in urgent_items:
                urgent_items.append(name)

        # ==================================================
        # 🔥 SUBSTITUTION MODE (IMPROVED)
        # ==================================================

        substitution_keywords = [
            "replace", "replacement", "substitute",
            "alternative", "instead of", "swap"
        ]

        if intent == "ingredient_substitution" or any(k in query_lower for k in substitution_keywords):

            ingredient = query_lower

            # remove substitution phrases
            for phrase in [
                "replace", "replacement for", "substitute",
                "substitute for", "alternative to",
                "instead of", "swap"
            ]:
                ingredient = ingredient.replace(phrase, "")

            ingredient = ingredient.strip()

            # fallback for long phrases
            words = ingredient.split()
            if len(words) > 2:
                ingredient = " ".join(words[-2:])

            missing = [{"name": ingredient}]

            substitutions = suggest_substitutions(
                missing,
                available_items
            )

            if substitutions:
                lines = []
                for sub in substitutions:
                    options = ", ".join(
                        [opt["name"] for opt in sub["substitute_with"]]
                    )
                    lines.append(f"🔁 {sub['missing']} → {options}")

                return {
                    "response": "Here are the best substitutions:\n\n" + "\n".join(lines)
                }

            return {
                "response": f"No substitutions found for '{ingredient}'."
            }

        # --------------------------------------------------
        # 🧠 Build intelligent prompt
        # --------------------------------------------------

        if available_items:

            if strict_mode:
                prompt = (
                    f"{query}. STRICT RULE: Use ONLY these ingredients: "
                    f"{', '.join(available_items)}. "
                    f"Return structured JSON only."
                )

            elif urgent_items:
                prompt = (
                    f"{query}. VERY IMPORTANT: You MUST include at least one of "
                    f"these expiring ingredients: {', '.join(urgent_items)}. "
                    f"Other available ingredients: {', '.join(available_items)}. "
                    f"Focus on reducing food waste. "
                    f"Return structured JSON only."
                )

            else:
                prompt = (
                    f"{query}. Use these ingredients if possible: "
                    f"{', '.join(available_items)}. "
                    f"Return structured JSON only."
                )

        else:
            prompt = f"{query}. Return structured JSON only."

        # --------------------------------------------------
        # 🤖 Call LLM
        # --------------------------------------------------

        try:
            text = suggest_dish(prompt)

            json_match = re.search(r"\{[\s\S]*\}", text)
            if not json_match:
                return {"error": "Recipe generation failed — no structured output"}

            parsed = json.loads(json_match.group(0))

            # --------------------------------------------------
            # 📦 Extract Ingredients
            # --------------------------------------------------

            ingredients = []
            raw_ingredients = parsed.get("ingredients", [])

            if isinstance(raw_ingredients, dict):
                ingredients = [
                    {"name": k, "amount": v}
                    for k, v in raw_ingredients.items()
                ]
            elif isinstance(raw_ingredients, list):
                for ing in raw_ingredients:
                    if isinstance(ing, dict):
                        ingredients.append({
                            "name": ing.get("name"),
                            "amount": ing.get("amount", "")
                        })

            # --------------------------------------------------
            # Instructions
            # --------------------------------------------------

            instructions = []
            raw_instructions = parsed.get("instructions", [])

            if isinstance(raw_instructions, dict):
                instructions = list(raw_instructions.values())
            elif isinstance(raw_instructions, list):
                instructions = raw_instructions

            # --------------------------------------------------
            # Missing ingredients
            # --------------------------------------------------

            missing_ingredients = []
            available_set = set(available_items)

            for ing in ingredients:
                ing_name = (ing.get("name") or "").lower()
                if ing_name and ing_name not in available_set:
                    missing_ingredients.append({
                        "name": ing.get("name"),
                        "quantity": ing.get("amount", ""),
                        "unit": ""
                    })

            # --------------------------------------------------
            # Substitution Engine
            # --------------------------------------------------

            substitutions = []

            if missing_ingredients:
                substitutions = suggest_substitutions(
                    missing_ingredients,
                    available_items
                )

                if substitutions:
                    substituted_items = {
                        sub["missing"].lower()
                        for sub in substitutions
                    }

                    missing_ingredients = [
                        m for m in missing_ingredients
                        if m["name"].lower() not in substituted_items
                    ]

            # --------------------------------------------------
            # STRICT MODE VALIDATION
            # --------------------------------------------------

            if strict_mode and missing_ingredients:
                return {
                    "error": (
                        "Cannot generate recipe using ONLY your inventory items. "
                        "Missing ingredients detected."
                    )
                }

            # --------------------------------------------------
            # Final Return
            # --------------------------------------------------

            return {
                "recipe_data": {
                    "name": parsed.get("dish_name", query.title()),
                    "ingredients": ingredients,
                    "instructions": instructions,
                    "servings": parsed.get("servings", 2),
                    "missing_ingredients": missing_ingredients,
                    "substitutions": substitutions,
                }
            }

        except Exception as e:
            return {"error": f"Recipe agent failed: {str(e)}"}
