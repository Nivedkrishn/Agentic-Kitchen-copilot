# agents/receipe_service/dish_suggester.py

from langchain_core.prompts import PromptTemplate
from agents.receipe_service.llm_config import get_llm
import json
import re

# ✅ Use Azure
llm = get_llm(provider="azure")

prompt = PromptTemplate(
    input_variables=["input"],
    template=(
        "You are a helpful cooking assistant.\n\n"
        "Given the following user input:\n"
        "{input}\n\n"
        "Your task is to suggest exactly ONE dish.\n\n"
        "IMPORTANT RULES:\n"
        "- Return ONLY valid JSON\n"
        "- Do NOT include explanations\n"
        "- Do NOT include markdown\n"
        "- Do NOT include ``` blocks\n\n"
        "Always return this JSON structure:\n\n"

        "{{\n"
        '  "dish_name": "Dish Name",\n'
        '  "ingredients": {{\n'
        '    "Ingredient 1": "quantity",\n'
        '    "Ingredient 2": "quantity"\n'
        "  }},\n"
        '  "instructions": {{\n'
        '    "Step1": "Do something",\n'
        '    "Step2": "Do something else"\n'
        "  }}\n"
        "}}\n"
    )
)

dish_suggestion_chain = prompt | llm


def _extract_json(text: str) -> str:
    """Safely extract JSON from LLM output."""
    text = re.sub(r"```json|```", "", text, flags=re.IGNORECASE).strip()
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found in LLM response")
    return match.group(0)


def suggest_dish(user_input: str) -> str:
    """Suggest a dish based on user input."""
    result = dish_suggestion_chain.invoke({"input": user_input})
    raw_text = result.content.strip()
    json_text = _extract_json(raw_text)
    json.loads(json_text)  # Validate JSON
    return json_text
