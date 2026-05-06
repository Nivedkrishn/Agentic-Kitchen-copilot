# agents/recipe_service/substitution_engine.py

"""
Advanced Substitution Engine
Supports:
- Vegan swaps
- Dairy-free swaps
- Gluten-free swaps
- Protein swaps
- Baking swaps
- Indian cooking swaps
- Healthy swaps
"""

SUBSTITUTION_MAP = {

    # --------------------------------------------------
    # FLOURS & GRAINS
    # --------------------------------------------------

    "idly flour": [
        {"name": "rice", "ratio": "3 parts"},
        {"name": "urad dal", "ratio": "1 part"},
    ],
    "maida": [
        {"name": "whole wheat flour", "ratio": "1:1"},
        {"name": "oats flour", "ratio": "1:1"},
        {"name": "rice flour", "ratio": "1:1"},
    ],
    "whole wheat flour": [
        {"name": "maida", "ratio": "1:1"},
        {"name": "oats flour", "ratio": "1:1"},
    ],
    "rice": [
        {"name": "millets", "ratio": "1:1"},
        {"name": "quinoa", "ratio": "1:1"},
        {"name": "brown rice", "ratio": "1:1"},
    ],
    "breadcrumbs": [
        {"name": "crushed cornflakes", "ratio": "1:1"},
        {"name": "oats powder", "ratio": "1:1"},
        {"name": "rava", "ratio": "1:1"},
    ],
    "cornflour": [
        {"name": "arrowroot powder", "ratio": "1:1"},
        {"name": "maida", "ratio": "1:1"},
    ],

    # --------------------------------------------------
    # DAIRY
    # --------------------------------------------------

    "milk": [
        {"name": "water", "ratio": "1:1"},
        {"name": "almond milk", "ratio": "1:1"},
        {"name": "soy milk", "ratio": "1:1"},
        {"name": "coconut milk", "ratio": "1:1"},
    ],
    "butter": [
        {"name": "ghee", "ratio": "1:1"},
        {"name": "oil", "ratio": "1:1"},
        {"name": "margarine", "ratio": "1:1"},
    ],
    "ghee": [
        {"name": "butter", "ratio": "1:1"},
        {"name": "oil", "ratio": "1:1"},
    ],
    "curd": [
        {"name": "lemon juice", "ratio": "1 tbsp per cup"},
        {"name": "vinegar", "ratio": "1 tsp per cup"},
    ],
    "cream": [
        {"name": "milk + butter", "ratio": "3:1"},
        {"name": "coconut cream", "ratio": "1:1"},
    ],
    "paneer": [
        {"name": "tofu", "ratio": "1:1"},
        {"name": "ricotta cheese", "ratio": "1:1"},
    ],

    # --------------------------------------------------
    # PROTEIN
    # --------------------------------------------------

    "chicken": [
        {"name": "paneer", "ratio": "1:1"},
        {"name": "tofu", "ratio": "1:1"},
        {"name": "mushroom", "ratio": "1:1"},
    ],
    "mutton": [
        {"name": "soy chunks", "ratio": "1:1"},
        {"name": "mushroom", "ratio": "1:1"},
    ],
    "fish": [
        {"name": "paneer", "ratio": "1:1"},
        {"name": "tofu", "ratio": "1:1"},
    ],
    "egg": [
        {"name": "banana", "ratio": "1 mashed per egg"},
        {"name": "flaxseed powder", "ratio": "1 tbsp + water"},
        {"name": "chia seeds", "ratio": "1 tbsp + water"},
        {"name": "curd", "ratio": "1/4 cup"},
    ],

    # --------------------------------------------------
    # SWEETENERS
    # --------------------------------------------------

    "sugar": [
        {"name": "jaggery", "ratio": "1:1"},
        {"name": "honey", "ratio": "3:4"},
        {"name": "brown sugar", "ratio": "1:1"},
    ],
    "brown sugar": [
        {"name": "white sugar + molasses", "ratio": "1:1"},
    ],
    "honey": [
        {"name": "jaggery syrup", "ratio": "1:1"},
        {"name": "maple syrup", "ratio": "1:1"},
    ],

    # --------------------------------------------------
    # SPICES
    # --------------------------------------------------

    "garam masala": [
        {"name": "cumin + coriander + cardamom", "ratio": "equal parts"},
    ],
    "red chilli powder": [
        {"name": "paprika", "ratio": "1:1"},
    ],
    "turmeric": [
        {"name": "mustard powder", "ratio": "1:1"},
    ],
    "coriander powder": [
        {"name": "cumin powder", "ratio": "1:1"},
    ],

    # --------------------------------------------------
    # SAUCES
    # --------------------------------------------------

    "soy sauce": [
        {"name": "tamari", "ratio": "1:1"},
        {"name": "salt + vinegar", "ratio": "adjust"},
    ],
    "vinegar": [
        {"name": "lemon juice", "ratio": "1:1"},
    ],
    "tomato puree": [
        {"name": "fresh tomatoes", "ratio": "blend 2 tomatoes"},
    ],
    "ginger garlic paste": [
        {"name": "fresh ginger + garlic", "ratio": "equal parts"},
    ],

    # --------------------------------------------------
    # VEGETABLE SWAPS
    # --------------------------------------------------

    "potato": [
        {"name": "sweet potato", "ratio": "1:1"},
        {"name": "raw banana", "ratio": "1:1"},
    ],
    "carrot": [
        {"name": "pumpkin", "ratio": "1:1"},
    ],
    "capsicum": [
        {"name": "bell pepper", "ratio": "1:1"},
    ],
    "spinach": [
        {"name": "methi leaves", "ratio": "1:1"},
    ],

    # --------------------------------------------------
    # BAKING
    # --------------------------------------------------

    "baking powder": [
        {"name": "baking soda + lemon juice", "ratio": "1:1"},
    ],
    "baking soda": [
        {"name": "baking powder", "ratio": "3:1"},
    ],

    # --------------------------------------------------
    # HEALTHY SWAPS
    # --------------------------------------------------

    "white rice": [
        {"name": "brown rice", "ratio": "1:1"},
        {"name": "millets", "ratio": "1:1"},
    ],
    "refined oil": [
        {"name": "olive oil", "ratio": "1:1"},
        {"name": "cold pressed oil", "ratio": "1:1"},
    ],
    "deep fry": [
        {"name": "air fry", "ratio": "same"},
        {"name": "bake", "ratio": "same"},
    ],
}


# --------------------------------------------------
# ENGINE LOGIC
# --------------------------------------------------

def suggest_substitutions(missing_ingredients, available_items):
    """
    Suggest substitutions ONLY if substitute exists in inventory.
    """

    substitutions = []
    available_items = [item.lower() for item in available_items]

    for item in missing_ingredients:
        ingredient_name = item["name"].lower()

        if ingredient_name in SUBSTITUTION_MAP:
            possible_options = SUBSTITUTION_MAP[ingredient_name]

            usable_options = [
                option
                for option in possible_options
                if option["name"].lower() in available_items
            ]

            if usable_options:
                substitutions.append({
                    "missing": ingredient_name,
                    "substitute_with": usable_options
                })

    return substitutions
