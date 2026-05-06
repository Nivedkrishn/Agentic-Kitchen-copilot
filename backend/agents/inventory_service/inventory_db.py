# agents/inventory_service/inventory_db.py

from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
from datetime import datetime, timedelta
from typing import Dict, Any

# --------------------------------------------------
# Embedding Model
# --------------------------------------------------

model = SentenceTransformer("all-MiniLM-L6-v2")

# --------------------------------------------------
# MongoDB Setup
# --------------------------------------------------

client = MongoClient(
    "mongodb+srv://kundy:Kundy%402005@agenticaikitchen.fmomlj6.mongodb.net/?appName=AgenticAIKitchen"
)

db = client["cluster1"]
collection = db["inventory_vectors"]

# --------------------------------------------------
# Perishability Rules
# --------------------------------------------------

PERISHABILITY_RULES = {

    # ------------------------
    # 🥛 Dairy (Very Perishable)
    # ------------------------
    "milk": 3,
    "curd": 3,
    "yogurt": 5,
    "paneer": 4,
    "butter": 30,
    "cheese": 30,
    "cream": 5,
    "ghee": 180,

    # ------------------------
    # 🍗 Meat / Protein
    # ------------------------
    "chicken": 2,
    "mutton": 2,
    "fish": 2,
    "prawns": 2,
    "egg": 14,
    "tofu": 5,

    # ------------------------
    # 🥬 Leafy Vegetables (Very Fast Expiry)
    # ------------------------
    "coriander": 2,
    "mint": 2,
    "spinach": 2,
    "lettuce": 3,
    "methi": 2,
    "spring onion": 3,

    # ------------------------
    # 🥕 Vegetables
    # ------------------------
    "tomato": 5,
    "onion": 10,
    "potato": 14,
    "carrot": 7,
    "beetroot": 7,
    "capsicum": 6,
    "bell pepper": 6,
    "brinjal": 4,
    "eggplant": 4,
    "cabbage": 10,
    "cauliflower": 6,
    "peas": 4,
    "beans": 5,
    "lady finger": 4,
    "bhindi": 4,
    "bottle gourd": 6,
    "lauki": 6,
    "ridge gourd": 5,
    "turai": 5,
    "pumpkin": 7,
    "kaddu": 7,
    "zucchini": 5,
    "mushroom": 3,
    "garlic": 30,
    "ginger": 21,

    # ------------------------
    # 🍎 Fruits
    # ------------------------
    "banana": 4,
    "apple": 14,
    "orange": 14,
    "grapes": 5,
    "watermelon": 4,
    "papaya": 4,
    "pomegranate": 10,
    "mango": 5,
    "guava": 5,
    "apricot": 5,
    "kiwi": 7,
    "pear": 7,
    "pineapple": 5,
    "strawberry": 3,
    "blueberry": 5,

    # ------------------------
    # 🌾 Grains & Staples
    # ------------------------
    "rice": 180,
    "brown rice": 180,
    "wheat flour": 90,
    "atta": 90,
    "maida": 120,
    "rava": 120,
    "semolina": 120,
    "idly flour": 7,
    "dosa batter": 3,
    "urad dal": 365,
    "toor dal": 365,
    "moong dal": 365,
    "chana dal": 365,
    "rajma": 365,
    "chickpeas": 365,

    # ------------------------
    # 🧂 Pantry
    # ------------------------
    "salt": 365,
    "sugar": 365,
    "jaggery": 180,
    "oil": 365,
    "olive oil": 365,
    "mustard oil": 365,
    "vinegar": 365,
    "soy sauce": 365,
    "tomato sauce": 180,
    "pickle": 365,
    "jam": 180,
    "peanut butter": 180,

    # ------------------------
    # 🥫 Packaged
    # ------------------------
    "bread": 4,
    "burger bun": 3,
    "pav": 3,
    "biscuits": 180,
    "noodles": 365,
    "pasta": 365,
    "cornflakes": 180,

    # ------------------------
    # 🧊 Refrigerated Leftovers
    # ------------------------
    "cooked rice": 2,
    "cooked dal": 2,
    "cooked sabzi": 2,
    "leftover curry": 2,
}


DEFAULT_EXPIRY_DAYS = 7


def calculate_expiry(item_name: str):
    days = PERISHABILITY_RULES.get(item_name.lower(), DEFAULT_EXPIRY_DAYS)
    expiry_date = datetime.now() + timedelta(days=days)
    return expiry_date, days


def parse_expiry_date(expiry_date_value: Any) -> datetime | None:
    if expiry_date_value in (None, ""):
        return None

    if isinstance(expiry_date_value, datetime):
        return expiry_date_value

    expiry_date_text = str(expiry_date_value).strip()

    if not expiry_date_text:
        return None

    try:
        if len(expiry_date_text) == 10:
            parsed_date = datetime.strptime(expiry_date_text, "%Y-%m-%d")
            return parsed_date + timedelta(days=1) - timedelta(seconds=1)

        normalized_expiry_date = expiry_date_text.replace("Z", "+00:00")
        parsed_date = datetime.fromisoformat(normalized_expiry_date)

        if parsed_date.tzinfo is not None:
            parsed_date = parsed_date.replace(tzinfo=None)

        return parsed_date
    except ValueError as exc:
        raise ValueError("Expiry date must be a valid date in YYYY-MM-DD format.") from exc


def update_inventory_item(original_item: str, updated_fields: Dict[str, Any]) -> Dict[str, Any]:
    original_name = original_item.lower().strip()
    new_name = updated_fields.get("item", "").lower().strip()
    quantity = str(updated_fields.get("quantity", "")).strip()
    parsed_expiry_date = parse_expiry_date(updated_fields.get("expiry_date"))

    if not original_name:
        raise ValueError("Original item name is required.")

    if not new_name:
        raise ValueError("Updated item name is required.")

    if not quantity:
        raise ValueError("Quantity is required.")

    existing_record = collection.find_one({"item": original_name})

    if not existing_record:
        raise ValueError("Inventory item not found.")

    if new_name != original_name:
        duplicate_record = collection.find_one({"item": new_name})

        if duplicate_record:
            raise ValueError("An inventory item with this name already exists.")

    stored_on = datetime.now()
    if parsed_expiry_date is None:
        expiry_date, expiry_days = calculate_expiry(new_name)
    else:
        expiry_date = parsed_expiry_date
        expiry_days = (expiry_date - stored_on).days

    days_remaining = (expiry_date - stored_on).days
    expired = days_remaining < 0
    urgent = 0 <= days_remaining <= 1
    embedding = model.encode(f"Item: {new_name}, Quantity: {quantity}").tolist()

    collection.update_one(
        {"_id": existing_record["_id"]},
        {
            "$set": {
                "item": new_name,
                "quantity": quantity,
                "stored_on": stored_on,
                "expiry_date": expiry_date,
                "expiry_days": expiry_days,
                "days_remaining": days_remaining,
                "urgent": urgent,
                "expired": expired,
                "embedding": embedding,
            }
        },
    )

    return {
        "name": new_name,
        "quantity": quantity,
        "expiry_date": expiry_date,
        "expiry_days": expiry_days,
        "days_remaining": days_remaining,
        "urgent": urgent,
        "expired": expired,
    }


def create_inventory_item(item_fields: Dict[str, Any]) -> Dict[str, Any]:
    item_name = item_fields.get("item", "").lower().strip()
    quantity = str(item_fields.get("quantity", "")).strip()
    parsed_expiry_date = parse_expiry_date(item_fields.get("expiry_date"))

    if not item_name:
        raise ValueError("Item name is required.")

    if not quantity:
        raise ValueError("Quantity is required.")

    existing_record = collection.find_one({"item": item_name})

    if existing_record:
        raise ValueError("An inventory item with this name already exists.")

    stored_on = datetime.now()

    if parsed_expiry_date is None:
        expiry_date, expiry_days = calculate_expiry(item_name)
    else:
        expiry_date = parsed_expiry_date
        expiry_days = (expiry_date - stored_on).days

    days_remaining = (expiry_date - stored_on).days
    expired = days_remaining < 0
    urgent = 0 <= days_remaining <= 1
    embedding = model.encode(f"Item: {item_name}, Quantity: {quantity}").tolist()

    collection.insert_one(
        {
            "item": item_name,
            "quantity": quantity,
            "stored_on": stored_on,
            "expiry_date": expiry_date,
            "expiry_days": expiry_days,
            "days_remaining": days_remaining,
            "urgent": urgent,
            "expired": expired,
            "embedding": embedding,
        }
    )

    return {
        "name": item_name,
        "quantity": quantity,
        "expiry_date": expiry_date,
        "expiry_days": expiry_days,
        "days_remaining": days_remaining,
        "urgent": urgent,
        "expired": expired,
    }


def delete_inventory_item(item_name: str) -> Dict[str, Any]:
    normalized_name = item_name.lower().strip()

    if not normalized_name:
        raise ValueError("Item name is required.")

    existing_record = collection.find_one({"item": normalized_name})

    if not existing_record:
        raise ValueError("Inventory item not found.")

    collection.delete_one({"_id": existing_record["_id"]})

    return {
        "name": normalized_name,
        "deleted": True,
    }


def upsert_inventory(json_list):
    """
    Upserts inventory items with expiry + embedding.
    """

    for entry in json_list:

        item = entry.get("item", "").lower().strip()
        quantity = entry.get("quantity", "1")

        if not item:
            continue

        stored_on = datetime.now()
        expiry_date, expiry_days = calculate_expiry(item)

        # Compute intelligent flags
        days_remaining = (expiry_date - stored_on).days
        urgent = days_remaining <= 1
        expired = days_remaining < 0

        # Generate embedding
        text = f"Item: {item}, Quantity: {quantity}"
        embedding = model.encode(text).tolist()

        # Upsert by item (not stored_on)
        collection.update_one(
            {"item": item},
            {
                "$set": {
                    "item": item,
                    "quantity": quantity,
                    "stored_on": stored_on,
                    "expiry_date": expiry_date,
                    "expiry_days": expiry_days,
                    "days_remaining": days_remaining,
                    "urgent": urgent,
                    "expired": expired,
                    "embedding": embedding,
                }
            },
            upsert=True,
        )


# --------------------------------------------------
# Vector Store
# --------------------------------------------------

def get_vectorstore():
    from langchain_community.vectorstores.mongodb_atlas import MongoDBAtlasVectorSearch
    from langchain.embeddings import HuggingFaceEmbeddings

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    vectorstore = MongoDBAtlasVectorSearch(
        collection=collection,
        embedding=embeddings,
        index_name="inv_search",
        text_key="item",
    )

    return vectorstore
