from datetime import datetime, timedelta
import base64
from io import BytesIO
import json
import re
from PIL import Image

from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
from openai import AzureOpenAI
from config import settings

# =========================================================
# 🔥 PERISHABILITY RULES
# =========================================================

PERISHABILITY_RULES = {
    "milk": 3,
    "coriander": 2,
    "spinach": 2,
    "paneer": 4,
    "tomato": 5,
    "onion": 10,
    "potato": 14,
    "carrot": 7,
    "rice": 180,
    "dal": 365,
    "oil": 365,
    "apricot": 5,
    "kaddu": 7,
}

DEFAULT_EXPIRY_DAYS = 7


def calculate_expiry(item_name: str, stored_on: datetime):
    days = PERISHABILITY_RULES.get(item_name.lower(), DEFAULT_EXPIRY_DAYS)
    expiry_date = stored_on + timedelta(days=days)
    return expiry_date, days


def calculate_days_remaining(expiry_date: datetime):
    return (expiry_date - datetime.now()).days


# =========================================================
# 🔥 EMBEDDING MODEL
# =========================================================

model = SentenceTransformer("all-MiniLM-L6-v2")

# =========================================================
# 🔥 AZURE OPENAI CLIENT
# =========================================================

azure_client = AzureOpenAI(
    api_key=settings.AZURE_OPENAI_API_KEY,
    azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
    api_version=settings.AZURE_OPENAI_API_VERSION,
)

# =========================================================
# 🔥 MONGODB
# =========================================================

client = MongoClient(
    "mongodb+srv://kundy:Kundy%402005@agenticaikitchen.fmomlj6.mongodb.net/?appName=AgenticAIKitchen"
)

db = client["cluster1"]
collection = db["inventory_vectors"]

# =========================================================
# 🔧 UTILITIES
# =========================================================


def parse_quantity(quantity_str):
    match = re.match(r"([\d.]+)\s*([a-zA-Z]*)", quantity_str.strip())
    if not match:
        return 0, ""
    value, unit = match.groups()
    return float(value), unit.lower()


def format_quantity(value, unit):
    if unit:
        return f"{value}{unit}"
    return str(int(value))


# =========================================================
# 📦 INVENTORY UPSERT WITH EXPIRY + URGENCY
# =========================================================


def upsert_inventory(json_list):
    logs = []

    for entry in json_list:
        item = entry.get("item", "").lower().strip()
        incoming_quantity = entry.get("quantity", "1")
        stored_on = datetime.now()

        if not item:
            continue

        incoming_value, incoming_unit = parse_quantity(incoming_quantity)
        existing_record = collection.find_one({"item": item})

        expiry_date, expiry_days = calculate_expiry(item, stored_on)

        # --------------------------------------------------
        # UPDATE EXISTING
        # --------------------------------------------------
        if existing_record:

            existing_value, existing_unit = parse_quantity(
                existing_record.get("quantity", "0")
            )

            if existing_unit != incoming_unit:
                logs.append(f"⚠️ Unit mismatch for '{item}', skipping update.")
                continue

            new_value = existing_value + incoming_value
            updated_quantity = format_quantity(new_value, incoming_unit)

            # 🔥 Reset expiry because new stock added
            new_expiry_date, new_expiry_days = calculate_expiry(item, stored_on)

            days_remaining = calculate_days_remaining(new_expiry_date)
            urgent = days_remaining <= 1

            collection.update_one(
                {"_id": existing_record["_id"]},
                {
                    "$set": {
                        "quantity": updated_quantity,
                        "stored_on": stored_on,
                        "expiry_date": new_expiry_date,
                        "expiry_days": new_expiry_days,
                        "days_remaining": days_remaining,
                        "urgent": urgent,
                    }
                },
            )

            logs.append(
                f"✅ Updated '{item}' → {updated_quantity} "
                f"(expires in {days_remaining} days)"
            )

        # --------------------------------------------------
        # INSERT NEW
        # --------------------------------------------------
        else:

            embedding = model.encode(
                f"Item: {item}, Quantity: {incoming_quantity}"
            ).tolist()

            days_remaining = calculate_days_remaining(expiry_date)
            urgent = days_remaining <= 1

            collection.insert_one(
                {
                    "item": item,
                    "quantity": incoming_quantity,
                    "stored_on": stored_on,
                    "expiry_date": expiry_date,
                    "expiry_days": expiry_days,
                    "days_remaining": days_remaining,
                    "urgent": urgent,
                    "embedding": embedding,
                }
            )

            logs.append(
                f"🆕 Inserted '{item}' ({incoming_quantity}) "
                f"(expires in {days_remaining} days)"
            )

    return logs


# =========================================================
# 🧠 AZURE VISION BILL PARSER
# =========================================================


def parse_bill(pil_image):
    print("🔍 Processing bill with adaptive parser...")
    
    try:
        # First try the reliable parser (vision-based)
        from .reliable_bill_parser import parse_bill_reliable
        
        try:
            result = parse_bill_reliable(pil_image)
            print(f"🔍 Vision-based parser completed successfully")
            return result
        except Exception as vision_error:
            print(f"❌ Vision-based parser failed: {vision_error}")
            print("🔄 Falling back to text-based parser...")
            
            # Fall back to text-based parser
            from .text_based_bill_parser import parse_bill_text_based
            result = parse_bill_text_based(pil_image)
            print(f"🔍 Text-based parser completed successfully")
            return result
        
    except Exception as e:
        print(f"❌ All parsers failed: {str(e)}")
        return {
            "logs": [],
            "accuracy": {"error": f"All parsers failed: {str(e)}"},
            "items": []
        }


# =========================================================
# 🧪 LOCAL TEST
# =========================================================

if __name__ == "__main__":
    image_path = "sample.jpg"
    image = Image.open(image_path).convert("RGB")
    print(parse_bill(image))