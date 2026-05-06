import logging
import re
from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from models.state import AgentState, InventoryData
from agents.inventory_service.inventory_store import fetch_all_inventory
from agents.inventory_service.bill_reader import upsert_inventory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InventoryAgent(BaseAgent):
    """
    Smart Inventory Agent
    - Tracks available items
    - Handles insert/update/delete directly
    - Detects expiring items
    - Detects missing ingredients
    """
    def __init__(self, gpt_client=None):
        self.gpt_client = gpt_client
    # --------------------------------------------------
    # Properties
    # --------------------------------------------------

    @property
    def name(self) -> str:
        return "inventory_agent"

    @property
    def required_input_keys(self) -> list[str]:
        return ["query"]

    # --------------------------------------------------
    # Utility: Extract item + quantity from query
    # --------------------------------------------------

    def _extract_item_and_quantity(self, query: str):

        """
        Examples supported:
        - add 2 litres of milk
        - bought 1kg tomato
        - add 500 g rice
        - add 5 eggs
        """

        pattern = r"(\d+\.?\d*)\s*(kg|g|litres?|liters?|ltr|l|ml|pieces?|pcs)?\s*(?:of\s+)?([a-zA-Z ]+)"
        match = re.search(pattern, query.lower())

        if not match:
            return None, None

        quantity_value = match.group(1)
        unit = match.group(2) or ""
        raw_item = match.group(3).strip()

        # Remove trailing unwanted words
        raw_item = re.sub(
            r"\b(to my inventory|in inventory|inventory|please|now)\b",
            "",
            raw_item
        ).strip()

        # Remove extra words after first noun phrase
        words = raw_item.split()
        if len(words) > 3:
            raw_item = " ".join(words[:3])

        quantity = f"{quantity_value}{unit}"

        return raw_item, quantity

    # --------------------------------------------------
    # Load inventory
    # --------------------------------------------------

    def _load_inventory(self) -> List[Dict[str, Any]]:
        try:
            return fetch_all_inventory() or []
        except Exception as e:
            logger.error(f"Inventory load error: {str(e)}")
            return []

    # --------------------------------------------------
    # Compute missing ingredients
    # --------------------------------------------------

    def _compute_missing(self, available_items, recipe_data):

        if not recipe_data:
            return []

        ingredients = recipe_data.get("ingredients", [])

        available_names = [
            item.get("name", "").lower()
            for item in available_items
        ]

        missing = []

        for ing in ingredients:
            ing_name = ing.get("name", "").lower()

            if ing_name and ing_name not in available_names:
                missing.append({
                    "name": ing.get("name"),
                    "quantity": ing.get("amount", "unknown"),
                    "unit": ""
                })

        return missing

    # --------------------------------------------------
    # Detect expiry query
    # --------------------------------------------------

    def _is_expiry_query(self, query: str) -> bool:
        keywords = ["expiring", "near expiry", "expire soon", "expired"]
        return any(k in query.lower() for k in keywords)

    # --------------------------------------------------
    # Detect insert intent manually
    # --------------------------------------------------

    def _is_insert_query(self, query: str) -> bool:
        insert_keywords = ["add", "bought", "purchase", "purchased", "insert"]
        return any(k in query.lower() for k in insert_keywords)

    # --------------------------------------------------
    # MAIN PROCESS
    # --------------------------------------------------

    async def process(self, state: AgentState) -> Dict[str, Any]:

        query = state.get("query", "").lower()

        # --------------------------------------------------
        # 1️⃣ HANDLE INSERT DIRECTLY
        # --------------------------------------------------

        if self._is_insert_query(query):

            item_name, quantity = self._extract_item_and_quantity(query)

            if item_name and quantity:

                upsert_inventory([
                    {
                        "item": item_name,
                        "quantity": quantity
                    }
                ])

                updated_inventory = self._load_inventory()

                return {
                    "inventory_data": InventoryData(
                        available=updated_inventory,
                        missing=[]
                    ),
                    "urgent_items": [
                        item for item in updated_inventory
                        if item.get("urgent") is True
                    ],
                    "response": f"✅ Added {quantity} of {item_name} to inventory."
                }

        # --------------------------------------------------
        # Load inventory
        # --------------------------------------------------

        available_items = self._load_inventory()

        urgent_items = [
            item for item in available_items
            if item.get("urgent") is True
        ]

        recipe_data = state.get("recipe_data", {})
        missing_ingredients = self._compute_missing(
            available_items,
            recipe_data
        )

        # --------------------------------------------------
        # 2️⃣ Expiry Query
        # --------------------------------------------------

        if self._is_expiry_query(query):
            return {
                "inventory_data": InventoryData(
                    available=available_items,
                    missing=[]
                ),
                "expiring_items": urgent_items,
                "urgent_items": urgent_items
            }

        # --------------------------------------------------
        # 3️⃣ Default Response
        # --------------------------------------------------

        return {
            "inventory_data": InventoryData(
                available=available_items,
                missing=missing_ingredients
            ),
            "urgent_items": urgent_items
        }
