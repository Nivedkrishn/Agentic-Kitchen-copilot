print("🔥 app.py loaded")

from io import BytesIO
from typing import Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from PIL import Image
from pymongo import MongoClient

import uvicorn
import logging
import re

from config import settings
from agents.health_diet_agent.db import init_db as init_nutrition_db, save_nutrition_entry, get_nutrition_history
from agents.inventory_service.bill_reader import parse_bill
from utils.accuracy_tracker import accuracy_tracker
from utils.conversation_memory_v2 import conversation_memory_v2
from agents.inventory_service.inventory_db import create_inventory_item, update_inventory_item, delete_inventory_item
from agents.inventory_service.inventory_store import fetch_all_inventory
from services.gpt_client import GPTClient
from router.parser import IntentParser
from router.orchestrator import WorkflowOrchestrator
from agents.inventory_agent import InventoryAgent
from agents.recipe_agent import RecipeAgent
from agents.shopping_agent import ShoppingAgent
from agents.health_agent import HealthAgent
from agents.substitution_agent import SubstitutionAgent
from agents.response_generator_agent import ResponseGeneratorAgent

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# --------------------------------------------------
# FastAPI App
# --------------------------------------------------

app = FastAPI(title="Agentic Kitchen Copilot API")

# --------------------------------------------------
# CORS Configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# --------------------------------------------------
# MongoDB Connection
# --------------------------------------------------

mongo_client = MongoClient(
    "mongodb+srv://kundy:Kundy%402005@agenticaikitchen.fmomlj6.mongodb.net/?appName=AgenticAIKitchen"
)

mongo_db = mongo_client["cluster1"]
inventory_collection = mongo_db["inventory_vectors"]

# --------------------------------------------------
# Lazy Global Objects
# --------------------------------------------------

gpt_client: GPTClient | None = None
intent_parser: IntentParser | None = None
orchestrator: WorkflowOrchestrator | None = None


# --------------------------------------------------
# Startup
# --------------------------------------------------

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 FastAPI started (lazy system initialization enabled)")


# --------------------------------------------------
# Lazy Initialization
# --------------------------------------------------

def init_system():
    global gpt_client, intent_parser, orchestrator

    if orchestrator is not None:
        return

    logger.info("⚙️ Initializing AI system components...")

    gpt_client = GPTClient(
        api_key=settings.AZURE_OPENAI_API_KEY,
        endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        deployment=settings.AZURE_OPENAI_DEPLOYMENT,
    )

    intent_parser = IntentParser(gpt_client=gpt_client)

    orchestrator = WorkflowOrchestrator()

    # Register agents
    orchestrator.register_agent(InventoryAgent(gpt_client=gpt_client))
    orchestrator.register_agent(RecipeAgent())
    orchestrator.register_agent(
        ShoppingAgent(
            gpt_client=gpt_client,
            google_api_key=settings.GOOGLE_API_KEY,
        )
    )
    orchestrator.register_agent(HealthAgent(gpt_client=gpt_client))
    orchestrator.register_agent(SubstitutionAgent(gpt_client=gpt_client))
    orchestrator.register_agent(ResponseGeneratorAgent(gpt_client=gpt_client))

    orchestrator.build_workflow()

    logger.info("✅ System initialized successfully")


# --------------------------------------------------
# Models
# --------------------------------------------------

class QueryRequest(BaseModel):
    query: str
    user_id: str = "anonymous"
    session_id: str = None

class NutritionLogRequest(BaseModel):
    recipe_name: str
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0
    fiber: float = 0
    sugar: float = 0
    sodium: float = 0


class InventoryCreateRequest(BaseModel):
    name: str
    quantity: str
    expiry_date: str | None = None


class InventoryUpdateRequest(BaseModel):
    original_name: str
    name: str
    quantity: str
    expiry_date: str | None = None


class InventoryDeleteRequest(BaseModel):
    name: str


# --------------------------------------------------
# Main Query Route
# --------------------------------------------------

@app.post("/query", response_model=Dict[str, Any])
async def process_query(request: QueryRequest):

    try:
        print(f"🔍 Processing query: {request.query}")
        print(f"🔍 User ID: {request.user_id}, Session ID: {request.session_id}")
        
        user_id = request.user_id or "anonymous"
        session_id = request.session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Get enhanced contextual prompt with conversation history
        try:
            contextual_prompt = conversation_memory_v2.get_contextual_prompt(user_id, request.query)
            print(f"🔍 Contextual prompt generated successfully")
        except Exception as e:
            print(f"❌ Contextual prompt failed: {e}")
            contextual_prompt = f"User query: {request.query}"  # Fallback

        # Parse user intent with context
        try:
            parser = IntentParser(gpt_client=gpt_client)
            parsed_intent = parser.parse_intent(request.query, contextual_prompt)
            print(f"🔍 Intent parsed: {parsed_intent.get('primary_intent', 'unknown')}")
        except Exception as e:
            print(f"❌ Intent parsing failed: {e}")
            # Fallback to basic intent
            parsed_intent = {
                "primary_intent": "recipe_generation",
                "required_agents": ["recipe_agent"],
                "entities": {}
            }

        # Initialize workflow orchestrator (use global instance)
        try:
            init_system()  # Ensure system is initialized
            print(f"🔍 Using global orchestrator")
        except Exception as e:
            print(f"❌ System initialization failed: {e}")
            raise HTTPException(status_code=500, detail=f"System initialization failed: {str(e)}")

        # Check for direct response (bypass orchestrator for simple responses)
        if parsed_intent.get("direct_response"):
            print(f"🔍 Using direct response for substitution")
            result = {"response": parsed_intent["direct_response"]}
        else:
            # Create initial state for workflow with context
            try:
                initial_state = {
                    "query": request.query,
                    "user_id": user_id,
                    "required_agents": parsed_intent.get("required_agents", []),
                    "strict_inventory": parsed_intent.get("strict_inventory", False),
                    "completed_agents": [],
                    "context": conversation_memory_v2.extract_context_from_conversation(user_id)
                }
                print(f"🔍 Initial state created")
            except Exception as e:
                print(f"❌ Initial state creation failed: {e}")
                raise HTTPException(status_code=500, detail=f"State creation failed: {str(e)}")

            result = await orchestrator.execute(initial_state)
            print(f"🔍 Orchestrator executed successfully")

            if result.get("error"):
                print(f"❌ Orchestrator error: {result['error']}")
                raise HTTPException(status_code=500, detail=result["error"])

            # Check if response was generated
            if not result.get("response"):
                print(f"❌ No response generated, result: {result}")
                # Generate a basic fallback response
                result["response"] = f"I received your query about '{request.query}' but couldn't generate a detailed response. Let me help you with a basic answer. Could you please rephrase your question or specify what you'd like to know about recipes, inventory, shopping, or nutrition?"

        # Track model accuracy for different agents
        try:
            # Track recipe generation
            if result.get("recipe_data"):
                success = bool(result["recipe_data"])
                confidence = getattr(result["recipe_data"], 'confidence', None) or 85.0  # Default confidence
                accuracy_tracker.track_recipe_generation(success, confidence)
            
            # Track health analysis
            if result.get("health_data"):
                success = bool(result["health_data"])
                confidence = getattr(result["health_data"], 'confidence', None) or 80.0
                accuracy_tracker.track_health_analysis(success, confidence)
            
            # Track shopping comparison
            if result.get("shopping_data"):
                success = bool(result["shopping_data"])
                confidence = getattr(result["shopping_data"], 'confidence', None) or 75.0
                accuracy_tracker.track_shopping_comparison(success, confidence)
            
            # Track intent classification (based on whether orchestrator completed successfully)
            intent_success = not result.get("error")
            confidence = 90.0 if intent_success else 30.0
            accuracy_tracker.track_intent_classification(intent_success, confidence)
            
        except Exception as e:
            logger.warning(f"Failed to track model accuracy: {e}")

        # Auto-log nutrition whenever recipe + health data are both present
        health_data = result.get("health_data")
        recipe_data = result.get("recipe_data")
        if health_data and recipe_data:
            try:
                r_name = recipe_data.get("name", "Unknown Recipe") if isinstance(recipe_data, dict) else getattr(recipe_data, "name", "Unknown Recipe")
                calories = health_data.get("calories_per_serving", 0) if isinstance(health_data, dict) else getattr(health_data, "calories_per_serving", 0)
                macros = health_data.get("macros", {}) if isinstance(health_data, dict) else getattr(health_data, "macros", {})
                if not isinstance(macros, dict):
                    macros = vars(macros) if hasattr(macros, "__dict__") else {}
                protein = macros.get("protein", 0)
                carbs = macros.get("carbs", macros.get("carbohydrates", 0))
                fat = macros.get("fat", 0)
                init_nutrition_db()
                save_nutrition_entry(
                    recipe_name=r_name,
                    calories=calories or 0,
                    protein=protein or 0,
                    carbs=carbs or 0,
                    fat=fat or 0,
                )
                logger.info(f"Auto-logged nutrition for '{r_name}'")
            except Exception as e:
                logger.warning(f"Auto-nutrition log skipped: {e}")

        # Store conversation in enhanced memory
        try:
            start_time = datetime.now()
            response_text = result.get("response", "") or str(result)
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            
            # Generate context summary
            context_summary = f"Intent: {parsed_intent.get('intent', 'unknown')}"
            if result.get("recipe_data"):
                context_summary += f" | Recipe: {result['recipe_data'].get('name', 'unknown')}"
            if result.get("health_data"):
                context_summary += f" | Health analysis provided"
            
            # Store with enhanced tracking
            conversation_id = conversation_memory_v2.store_conversation(
                user_id=user_id,
                session_id=session_id,
                query=request.query,
                response=response_text,
                intent=parsed_intent.get("intent"),
                entities=parsed_intent.get("entities"),
                context_summary=context_summary,
                user_preferences=conversation_memory_v2.get_user_profile(user_id),
                response_time_ms=int(response_time)
            )
            
            # Learn and update user profile from conversation
            await learn_user_preferences_v2(user_id, request.query, result)
            
            logger.info(f"✅ Stored conversation {conversation_id} for user {user_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to store conversation: {e}")

        return result

    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def learn_user_preferences_v2(user_id: str, query: str, result: Dict):
    """Learn user preferences from conversation and update profile"""
    try:
        profile = conversation_memory_v2.get_user_profile(user_id)
        
        # Extract food preferences from query and response
        foods_mentioned = []
        
        # Look for food mentions in the query
        food_patterns = [
            r'\b(tomato|potato|onion|garlic|ginger|rice|dal|chicken|fish|egg|milk|bread|cheese|butter|oil|salt|sugar|chili|turmeric|cumin|coriander)\b',
            r'\b(apple|banana|orange|mango|grapes|papaya|strawberry|blueberry)\b',
            r'\b(carrot|cabbage|spinach|broccoli|cauliflower|peas|corn|beans)\b'
        ]
        
        for pattern in food_patterns:
            matches = re.findall(pattern, query.lower())
            foods_mentioned.extend(matches)
        
        # Extract recipe data if available
        recipe_data = result.get("recipe_data", {})
        if recipe_data:
            recipe_name = recipe_data.get("name", "")
            if recipe_name:
                foods_mentioned.append(recipe_name)
            
            # Extract ingredients
            ingredients = recipe_data.get("ingredients", [])
            if isinstance(ingredients, list):
                foods_mentioned.extend(ingredients)
        
        # Extract dietary restrictions
        dietary_keywords = ['vegetarian', 'vegan', 'gluten-free', 'dairy-free', 'low-carb', 'keto', 'paleo']
        dietary_restrictions = []
        for keyword in dietary_keywords:
            if keyword in query.lower():
                dietary_restrictions.append(keyword)
        
        # Extract allergies
        allergy_keywords = ['allergic', 'allergy', 'cannot eat', 'avoid', 'sensitive to']
        allergies = []
        for keyword in allergy_keywords:
            if keyword in query.lower():
                # Try to extract what they're allergic to
                for food in foods_mentioned:
                    if f"allergic to {food}" in query.lower() or f"allergy {food}" in query.lower():
                        allergies.append(food)
        
        # Update profile with learned preferences
        updated_profile = {
            'preferences': profile.get('preferences', {}),
            'dietary_restrictions': list(set(profile.get('dietary_restrictions', []) + dietary_restrictions)),
            'favorite_foods': list(set(profile.get('favorite_foods', []) + foods_mentioned[-10:])),  # Keep last 10
            'allergies': list(set(profile.get('allergies', []) + allergies)),
            'cooking_skill': profile.get('cooking_skill', 'beginner'),
            'family_size': profile.get('family_size', 1)
        }
        
        # Update if new information learned
        if (dietary_restrictions or allergies or foods_mentioned or 
            len(updated_profile['favorite_foods']) > len(profile.get('favorite_foods', []))):
            conversation_memory_v2.update_user_profile(user_id, updated_profile)
            logger.info(f"✅ Updated user profile for {user_id}: learned {len(foods_mentioned)} foods, {len(dietary_restrictions)} restrictions")
            
    except Exception as e:
        logger.warning(f"Failed to learn user preferences: {e}")


# --------------------------------------------------
# Bill OCR Route
# --------------------------------------------------

@app.post("/bill", response_model=Dict[str, Any])
async def parse_grocery_bill(file: UploadFile = File(...)):

    try:
        image_data = await file.read()
        image = Image.open(BytesIO(image_data)).convert("RGB")

        result = parse_bill(image)
        logger.info(f"Bill parsing result: {result}")

        # Track bill parsing accuracy
        success = bool(result and isinstance(result, dict) and (result.get('logs') or result.get('items')))
        ocr_confidence = result.get('accuracy', {}).get('ocr_confidence') if isinstance(result, dict) else None
        items_count = len(result.get('logs', [])) if isinstance(result, dict) else 0
        
        accuracy_tracker.track_bill_parsing(
            success=success,
            ocr_confidence=ocr_confidence,
            items_extracted=items_count
        )

        # After parsing, fetch updated inventory to show what was actually added
        updated_inventory = fetch_all_inventory()

        return {
            "logs": result.get('logs', []) if isinstance(result, dict) else result,
            "accuracy": result.get('accuracy', {}) if isinstance(result, dict) else {},
            "items": updated_inventory,
            "message": f"Processed bill. Updated {len(updated_inventory)} items in inventory."
        }

    except Exception as e:
        logger.error(f"User profile fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/inventory", response_model=Dict[str, Any])
async def add_inventory_item(request: InventoryCreateRequest):
    try:
        created_item = create_inventory_item(
            {
                "item": request.name,
                "quantity": request.quantity,
                "expiry_date": request.expiry_date,
            }
        )

        return {
            "message": f"Added {request.name} successfully.",
            "item": created_item,
            "items": fetch_all_inventory(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Inventory create failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/inventory", response_model=Dict[str, Any])
async def edit_inventory_item(request: InventoryUpdateRequest):
    try:
        updated_item = update_inventory_item(
            request.original_name,
            {
                "item": request.name,
                "quantity": request.quantity,
                "expiry_date": request.expiry_date,
            },
        )

        return {
            "message": f"Updated {request.original_name} successfully.",
            "item": updated_item,
            "items": fetch_all_inventory(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Inventory update failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/inventory", response_model=Dict[str, Any])
async def remove_inventory_item(request: InventoryDeleteRequest):
    try:
        deleted_item = delete_inventory_item(request.name)
        return {
            "message": f"Deleted {request.name} successfully.",
            "item": deleted_item,
            "items": fetch_all_inventory(),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Inventory delete failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------------------------
# INVENTORY GET ENDPOINT
# --------------------------------------------------

@app.get("/inventory", response_model=Dict[str, Any])
async def get_all_inventory():
    """Fetch all inventory items"""
    try:
        inventory_items = fetch_all_inventory()
        return {
            "success": True,
            "items": inventory_items,  # Changed from "data" to "items" to match frontend expectation
            "count": len(inventory_items)
        }
    except Exception as e:
        logger.error(f"Failed to fetch inventory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# EXPIRY ENDPOINT (Objective 1 Completion)
# --------------------------------------------------

@app.get("/inventory/expiring")
async def get_expiring_items():
    """
    Returns:
    - expired items
    - items expiring within 2 days
    """

    now = datetime.now()

    expired = []
    expiring_soon = []

    for item in inventory_collection.find():

        expiry = item.get("expiry_date")

        if not expiry:
            continue

        try:
            # Convert ISO string to datetime if necessary
            if isinstance(expiry, str):
                expiry = datetime.fromisoformat(expiry)

            days_left = (expiry - now).days

            item_data = {
                "item": item.get("item"),
                "quantity": item.get("quantity"),
                "days_remaining": days_left
            }

            if days_left < 0:
                expired.append(item_data)

            elif days_left <= 2:
                expiring_soon.append(item_data)

        except Exception:
            continue

    return {
        "expired_items": expired,
        "expiring_soon": expiring_soon
    }


# --------------------------------------------------
# Conversation History API
# --------------------------------------------------

@app.get("/conversation-history", response_model=Dict[str, Any])
async def get_conversation_history(user_id: str = "anonymous", limit: int = 10, days: int = 30):
    try:
        history = conversation_memory_v2.get_conversation_history(user_id, limit, days)
        summary = conversation_memory_v2.format_conversation_summary(user_id)
        
        return {
            "user_id": user_id,
            "conversation_summary": summary,
            "history": history,
            "total_conversations": len(history)
        }
    except Exception as e:
        logger.error(f"Conversation history fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user-profile", response_model=Dict[str, Any])
async def get_user_profile(user_id: str = "anonymous"):
    try:
        profile = conversation_memory_v2.get_user_profile(user_id)
        summary = conversation_memory_v2.format_conversation_summary(user_id)
        
        return {
            "user_id": user_id,
            "profile": profile,
            "conversation_stats": summary["conversation_stats"],
            "recent_conversations": summary["recent_conversations"]
        }
    except Exception as e:
        logger.error(f"User profile fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------------------------
# Nutrition
# --------------------------------------------------

@app.post("/nutrition", response_model=Dict[str, Any])
async def log_nutrition(request: NutritionLogRequest):
    try:
        init_nutrition_db()
        record_id = save_nutrition_entry(
            recipe_name=request.recipe_name,
            calories=request.calories,
            protein=request.protein,
            carbs=request.carbs,
            fat=request.fat,
            fiber=request.fiber,
            sugar=request.sugar,
            sodium=request.sodium,
        )
        return {"message": f"Logged '{request.recipe_name}' to nutrition dashboard.", "id": record_id}
    except Exception as e:
        logger.error(f"Nutrition log failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/nutrition", response_model=Dict[str, Any])
async def get_nutrition(days: int = 7):
    try:
        init_nutrition_db()
        records = get_nutrition_history(user_id="anonymous", limit=50, days=days)
        return {"records": records}
    except Exception as e:
        logger.error(f"Nutrition fetch failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------------------------
# Model Accuracy Endpoint
# --------------------------------------------------

@app.get("/model-accuracy", response_model=Dict[str, Any])
async def get_model_accuracy():
    try:
        print("🔍 API: Model accuracy endpoint called")
        metrics = accuracy_tracker.get_all_metrics()
        print(f"🔍 API: Returning metrics: {metrics}")
        return metrics
    except Exception as e:
        logger.error(f"Model accuracy fetch failed: {str(e)}")
        print(f"❌ API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --------------------------------------------------
# Health
# --------------------------------------------------

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "backend": "running"
    }


# --------------------------------------------------
# Root
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Agentic Kitchen Copilot backend is running 🚀",
        "docs": "/docs",
        "health": "/health"
    }


# --------------------------------------------------
# Local Run
# --------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8006,
        reload=False,
    )
