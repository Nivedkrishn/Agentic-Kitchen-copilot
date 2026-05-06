from typing import Dict, List, Any
import json
import re

from langchain_community.tools import DuckDuckGoSearchResults
from langchain_core.tools import Tool   # ✅ FIXED IMPORT
from langchain_core.prompts import PromptTemplate

from models.state import MacroNutrient, IngredientNutrition
from agents.health_diet_agent.utils.logger import setup_logger


class NutritionSearchTool:
    """Tool for searching nutrition information using web search."""

    def __init__(self, _=None):  # kept for backward compatibility
        self.logger = setup_logger(__name__)
        self.logger.info("Initializing NutritionSearchTool")

        self.search_tool = DuckDuckGoSearchResults(
            output_format="list",
            num_results=5
        )
        self.include_sources = True

    def search_ingredient_nutrition(
        self,
        ingredient: str,
        amount: str = None
    ) -> Dict[str, Any]:
        """Search for nutrition information of a specific ingredient."""
        self.logger.info(
            f"Searching nutrition for ingredient: {ingredient}, amount: {amount or '100g'}"
        )

        search_query = (
            f"nutrition facts calories protein carbs fat {ingredient} {amount or '100g'}"
        )
        results = self.search_tool.invoke(search_query)

        processed_results = []
        sources = []

        if results:
            for result in results:
                processed_results.append(result)

                if isinstance(result, dict) and "title" in result and "link" in result:
                    sources.append(
                        {
                            "title": result["title"],
                            "url": result["link"],
                            "snippet": result.get("snippet", "")
                        }
                    )

        return {
            "ingredient": ingredient,
            "amount": amount or "100g",
            "search_results": processed_results,
            "sources": sources
        }

    def search_recipe_nutrition(
        self,
        recipe_name: str,
        ingredients: List[str] = None
    ) -> Dict[str, Any]:
        """Search for nutrition information of a complete recipe."""
        self.logger.info(f"Searching nutrition for recipe: {recipe_name}")

        search_query = f"nutrition facts calories macros {recipe_name} recipe"
        if ingredients:
            search_query += f" with {' '.join(ingredients[:3])}"

        results = self.search_tool.invoke(search_query)

        processed_results = []
        sources = []

        if results:
            for result in results:
                processed_results.append(result)

                if isinstance(result, dict) and "title" in result and "link" in result:
                    sources.append(
                        {
                            "title": result["title"],
                            "url": result["link"],
                            "snippet": result.get("snippet", "")
                        }
                    )

        return {
            "recipe": recipe_name,
            "search_results": processed_results,
            "sources": sources
        }

    def search_cooking_method_impact(
        self,
        cooking_method: str,
        ingredient: str
    ) -> Dict[str, Any]:
        """Search for how cooking methods affect nutrition."""
        self.logger.info(
            f"Searching nutrition impact of {cooking_method} on {ingredient}"
        )

        search_query = (
            f"nutrition impact {cooking_method} {ingredient} calories protein fat"
        )
        results = self.search_tool.invoke(search_query)

        processed_results = []
        sources = []

        if results:
            for result in results:
                processed_results.append(result)

                if isinstance(result, dict) and "title" in result and "link" in result:
                    sources.append(
                        {
                            "title": result["title"],
                            "url": result["link"],
                            "snippet": result.get("snippet", "")
                        }
                    )

        return {
            "cooking_method": cooking_method,
            "ingredient": ingredient,
            "search_results": processed_results,
            "sources": sources
        }


def create_nutrition_search_tools(_=None) -> List[Tool]:
    """Create LangChain tools for nutrition searching."""
    nutrition_searcher = NutritionSearchTool()

    ingredient_tool = Tool(
        name="search_ingredient_nutrition",
        description=(
            "Search nutrition information (calories, protein, carbs, fat, fiber) "
            "for an ingredient. Format: ingredient | amount"
        ),
        func=lambda query: nutrition_searcher.search_ingredient_nutrition(
            *query.split(" | ", 1)
            if " | " in query
            else (query, None)
        ),
    )

    recipe_tool = Tool(
        name="search_recipe_nutrition",
        description="Search nutrition information for a complete recipe or dish",
        func=nutrition_searcher.search_recipe_nutrition,
    )

    cooking_impact_tool = Tool(
        name="search_cooking_impact",
        description=(
            "Search how cooking methods affect nutrition. "
            "Format: cooking_method | ingredient"
        ),
        func=lambda query: nutrition_searcher.search_cooking_method_impact(
            *query.split(" | ", 1)
        ),
    )

    return [ingredient_tool, recipe_tool, cooking_impact_tool]
