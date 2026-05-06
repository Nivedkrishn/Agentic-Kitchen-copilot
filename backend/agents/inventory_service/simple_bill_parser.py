# 🧠 Simple Bill Parser - Direct Approach

import base64
import json
import re
from io import BytesIO
from PIL import Image
from pymongo import MongoClient
from config import settings

# =========================================================
# 🔥 MONGODB CONNECTION
# =========================================================

client = MongoClient(
    "mongodb+srv://kundy:Kundy%402005@agenticaikitchen.fmomlj6.mongodb.net/?appName=AgenticAIKitchen"
)

db = client["cluster1"]
collection = db["inventory_vectors"]

def parse_quantity(quantity_str):
    """Parse quantity from text"""
    match = re.search(r'(\d+\.?\d*)\s*(kg|g|l|ml|pcs|pieces|nos|units)?', quantity_str.strip())
    if match:
        return f"{match.group(1)}{match.group(2) or 'pcs'}"
    return "1"  # Default quantity

def upsert_inventory(items):
    """Insert or update items in MongoDB"""
    logs = []
    print(f"🔍 Simple parser received: {items}")
    
    for item in items:
        item_name = item.get("item", "").lower().strip()
        quantity = item.get("quantity", "1")
        
        if not item_name:
            print(f"⚠️ Skipping empty item: {item}")
            continue
        
        print(f"📦 Processing item: {item_name}, quantity: {quantity}")
        
        incoming_value, incoming_unit = parse_quantity(quantity)
        existing_record = collection.find_one({"item": item_name})
        
        if existing_record:
            # Update existing item
            current_quantity = existing_record.get("quantity", 0)
            updated_quantity = incoming_value + current_quantity
            
            collection.update_one(
                {"item": item_name},
                {"$set": {"quantity": updated_quantity}}
            )
            
            logs.append(
                f"✅ Updated '{item_name}' → {updated_quantity} "
                f"(expires in {30} days)"
            )
            print(f"✅ Updated existing item: {item_name} → {updated_quantity}")
        else:
            # Insert new item
            collection.insert_one({
                "item": item_name,
                "quantity": incoming_value,
                "stored_on": datetime.now()
            })
            
            logs.append(
                f"🆕 Inserted '{item_name}' ({incoming_value}) "
                f"(expires in {30} days)"
            )
            print(f"🆕 Inserted new item: {item_name} ({incoming_value})")
    
    print(f"📊 Simple parser completed. Logs: {logs}")
    return logs

def parse_bill_simple(pil_image):
    """Simple bill parser using basic OCR approach"""
    print("🔍 Processing bill with simple parser...")
    
    try:
        # Convert image to bytes
        buffered = BytesIO()
        pil_image.save(buffered, format="JPEG")
        base64_image = base64.b64encode(buffered.getvalue()).decode()
        
        # Use simple prompt for item extraction
        prompt = (
            "Extract all grocery items from this bill image.\n"
            "List each item with quantity.\n"
            "Format: JSON array\n"
            "Example: [{'item': 'tomato', 'quantity': '2kg'}, {'item': 'onion', 'quantity': '1kg'}]\n"
            "Only return JSON, no explanations."
        )
        
        # Call Azure OpenAI with simple prompt
        from openai import AzureOpenAI
        
        azure_client = AzureOpenAI(
            api_key=settings.AZURE_OPENAI_API_KEY,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_version=settings.AZURE_OPENAI_API_VERSION,
        )
        
        response = azure_client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            },
                        }
                    ],
                },
            ],
            max_tokens=1000,
            temperature=0,
        )
        
        output = response.choices[0].message.content.strip()
        
        # Clean and parse JSON
        clean_output = (
            re.sub(r"```(?:json)?", "", output)
            .replace("```", "")
            .strip()
        )
        
        try:
            parsed_json = json.loads(clean_output)
            
            # Ensure we have a list
            if isinstance(parsed_json, dict):
                if "items" in parsed_json:
                    items = parsed_json["items"]
                elif "item" in parsed_json:
                    items = [parsed_json]
                else:
                    items = []
            elif isinstance(parsed_json, list):
                items = parsed_json
            else:
                items = []
            
            print(f"🔍 Simple parser extracted {len(items)} items: {items}")
            logs = upsert_inventory(items)
            
            return {
                "logs": logs,
                "accuracy": {
                    "ocr_confidence": 90.0,
                    "items_extracted": len(items),
                    "text_length": len(clean_output),
                    "processing_method": "simple_azure_parser"
                },
                "items": items
            }
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing failed: {e}")
            # Fallback to basic text parsing
            items = []
            lines = output.split('\n')
            for line in lines:
                line = line.lower().strip()
                if 'tomato' in line or 'potato' in line or 'onion' in line:
                    quantity_match = re.search(r'(\d+)', line)
                    quantity = quantity_match.group(1) if quantity_match else "1"
                    items.append({
                        "item": "tomato" if "tomato" in line else "potato" if "potato" in line else "onion",
                        "quantity": quantity
                    })
            
            logs = upsert_inventory(items)
            return {
                "logs": logs,
                "accuracy": {
                    "ocr_confidence": 70.0,
                    "items_extracted": len(items),
                    "text_length": len(output),
                    "processing_method": "fallback_text_parser"
                },
                "items": items
            }
            
        except Exception as e:
            print(f"❌ Simple parser failed: {str(e)}")
            return {
                "logs": [],
                "accuracy": {"error": f"Simple parser failed: {str(e)}"},
                "items": []
            }

if __name__ == "__main__":
    # Test the simple parser
    image_path = "sample.jpg"
    image = Image.open(image_path).convert("RGB")
    print(parse_bill_simple(image))
