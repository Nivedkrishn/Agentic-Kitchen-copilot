# agents/inventory_service/inventory_store.py

from pymongo import MongoClient
from datetime import datetime
from typing import List, Dict, Any

client = MongoClient(
    "mongodb+srv://kundy:Kundy%402005@agenticaikitchen.fmomlj6.mongodb.net/?appName=AgenticAIKitchen"
)

db = client["cluster1"]
collection = db["inventory_vectors"]


def fetch_all_inventory() -> List[Dict[str, Any]]:
    """
    Smart inventory fetch with expiry intelligence.

    - Calculates days_remaining dynamically
    - Marks urgent (<=1 day left)
    - Marks expired (<0 days)
    - Handles ISO datetime safely
    - Updates DB only when values change
    """

    inventory_list = []

    try:
        now = datetime.now()
        records = collection.find()

        for doc in records:

            item_name = doc.get("item")
            quantity = doc.get("quantity")
            unit = doc.get("unit", "unknown")
            expiry_date = doc.get("expiry_date")

            if not item_name:
                continue

            days_remaining = None
            urgent = False
            expired = False

            # --------------------------------------------------
            # Handle expiry calculation safely
            # --------------------------------------------------
            if expiry_date:
                try:
                    if isinstance(expiry_date, str):
                        expiry_date = datetime.fromisoformat(expiry_date)

                    delta = expiry_date - now
                    days_remaining = delta.days

                    if days_remaining < 0:
                        expired = True
                        urgent = False
                    elif days_remaining <= 1:
                        urgent = True

                except Exception:
                    days_remaining = None
                    urgent = False
                    expired = False

            # --------------------------------------------------
            # Update Mongo ONLY if values changed
            # --------------------------------------------------
            try:
                if (
                    doc.get("days_remaining") != days_remaining
                    or doc.get("urgent") != urgent
                    or doc.get("expired") != expired
                ):
                    collection.update_one(
                        {"_id": doc["_id"]},
                        {
                            "$set": {
                                "days_remaining": days_remaining,
                                "urgent": urgent,
                                "expired": expired,
                            }
                        },
                    )
            except Exception:
                pass  # Never break inventory fetch

            # --------------------------------------------------
            # Append structured inventory record
            # --------------------------------------------------
            inventory_list.append(
                {
                    "name": item_name,
                    "quantity": quantity,
                    "unit": unit,
                    "expiry_date": expiry_date,
                    "days_remaining": days_remaining,
                    "urgent": urgent,
                    "expired": expired,
                }
            )

        return inventory_list

    except Exception as e:
        print(f"❌ Error fetching inventory: {e}")
        return []
