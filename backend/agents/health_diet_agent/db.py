"""
Database Module for Nutrition Agent

This module handles database operations for storing nutrition inquiries and results.
It uses SQLite for persistence.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

from models.state import MacroNutrient
from agents.health_diet_agent.utils.logger import setup_logger

logger = setup_logger(__name__)

# -------------------------------------------------------------------
# Database path handling (FIXED)
# -------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "db")
DB_FILE = os.path.join(DB_DIR, "nutrition_records.db")


# -------------------------------------------------------------------
# Initialization
# -------------------------------------------------------------------
def init_db():
    """Initialize the database with the required tables if they don't exist."""
    logger.info(f"Initializing database at {DB_FILE}")

    # ✅ ENSURE DIRECTORY EXISTS
    os.makedirs(DB_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS nutrition_inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query_text TEXT NOT NULL,
        query_type TEXT NOT NULL,
        timestamp DATETIME NOT NULL,
        user_id TEXT DEFAULT 'anonymous'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS nutrition_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inquiry_id INTEGER NOT NULL,
        recipe_name TEXT,
        servings INTEGER DEFAULT 1,
        calories REAL,
        protein REAL,
        carbohydrates REAL,
        fat REAL,
        fiber REAL,
        sugar REAL,
        sodium REAL,
        raw_analysis TEXT,
        FOREIGN KEY (inquiry_id) REFERENCES nutrition_inquiries (id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ingredient_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nutrition_record_id INTEGER NOT NULL,
        ingredient_name TEXT NOT NULL,
        amount TEXT,
        calories REAL,
        protein REAL,
        carbohydrates REAL,
        fat REAL,
        fiber REAL,
        sugar REAL,
        sodium REAL,
        FOREIGN KEY (nutrition_record_id) REFERENCES nutrition_records (id)
    )
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")


# -------------------------------------------------------------------
# Save
# -------------------------------------------------------------------
def save_nutrition_inquiry(
    query_text: str,
    query_type: str,
    macros: MacroNutrient,
    raw_analysis: Dict[str, Any],
    recipe_name: Optional[str] = None,
    servings: int = 1,
    ingredients: Optional[List[Dict[str, Any]]] = None,
    user_id: str = "anonymous",
) -> int:

    os.makedirs(DB_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    try:
        timestamp = datetime.now().isoformat()

        cursor.execute(
            """
            INSERT INTO nutrition_inquiries (query_text, query_type, timestamp, user_id)
            VALUES (?, ?, ?, ?)
            """,
            (query_text, query_type, timestamp, user_id),
        )
        inquiry_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO nutrition_records (
                inquiry_id, recipe_name, servings, calories, protein,
                carbohydrates, fat, fiber, sugar, sodium, raw_analysis
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inquiry_id,
                recipe_name,
                servings,
                macros.calories,
                macros.protein,
                macros.carbohydrates,
                macros.fat,
                macros.fiber,
                macros.sugar,
                macros.sodium,
                json.dumps(raw_analysis),
            ),
        )

        nutrition_record_id = cursor.lastrowid

        if ingredients:
            for ing in ingredients:
                ing_macros = ing.get("macros", {})

                cursor.execute(
                    """
                    INSERT INTO ingredient_records (
                        nutrition_record_id, ingredient_name, amount,
                        calories, protein, carbohydrates, fat, fiber, sugar, sodium
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        nutrition_record_id,
                        ing.get("ingredient", ""),
                        ing.get("amount", ""),
                        ing_macros.get("calories"),
                        ing_macros.get("protein"),
                        ing_macros.get("carbohydrates"),
                        ing_macros.get("fat"),
                        ing_macros.get("fiber"),
                        ing_macros.get("sugar"),
                        ing_macros.get("sodium"),
                    ),
                )

        conn.commit()
        logger.info(f"Saved nutrition inquiry with ID {inquiry_id}")
        return inquiry_id

    except Exception as e:
        conn.rollback()
        logger.error(f"Error saving nutrition inquiry: {e}")
        raise
    finally:
        conn.close()


# -------------------------------------------------------------------
# Read / Trends / Delete
# -------------------------------------------------------------------

def get_nutrition_history(
    user_id: str = "anonymous",
    limit: int = 20,
    days: int = 30,
) -> List[Dict[str, Any]]:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT
                nr.id,
                ni.query_text,
                nr.recipe_name,
                ni.timestamp,
                nr.calories,
                nr.protein,
                nr.carbohydrates,
                nr.fat,
                nr.fiber,
                nr.sugar,
                nr.sodium
            FROM nutrition_records nr
            JOIN nutrition_inquiries ni ON nr.inquiry_id = ni.id
            WHERE ni.user_id = ?
              AND ni.timestamp >= datetime('now', ? || ' days')
            ORDER BY ni.timestamp DESC
            LIMIT ?
            """,
            (user_id, f"-{days}", limit),
        )
        rows = cursor.fetchall()
        return [
            {
                "id": row[0],
                "query_text": row[1] or "",
                "recipe_name": row[2] or row[1] or "Unknown",
                "date": row[3][:10] if row[3] else "",
                "calories": round(row[4] or 0, 1),
                "protein": round(row[5] or 0, 1),
                "carbs": round(row[6] or 0, 1),
                "fat": round(row[7] or 0, 1),
                "fiber": round(row[8] or 0, 1),
                "sugar": round(row[9] or 0, 1),
                "sodium": round(row[10] or 0, 1),
            }
            for row in rows
        ]
    finally:
        conn.close()


def save_nutrition_entry(
    recipe_name: str,
    calories: float,
    protein: float,
    carbs: float,
    fat: float,
    fiber: float = 0,
    sugar: float = 0,
    sodium: float = 0,
    query_text: str = "",
    user_id: str = "anonymous",
) -> int:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        timestamp = datetime.now().isoformat()
        cursor.execute(
            """
            INSERT INTO nutrition_inquiries (query_text, query_type, timestamp, user_id)
            VALUES (?, ?, ?, ?)
            """,
            (query_text or recipe_name, "manual_log", timestamp, user_id),
        )
        inquiry_id = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO nutrition_records (
                inquiry_id, recipe_name, servings, calories, protein,
                carbohydrates, fat, fiber, sugar, sodium, raw_analysis
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inquiry_id, recipe_name, 1,
                calories, protein, carbs, fat, fiber, sugar, sodium,
                "{}",
            ),
        )
        conn.commit()
        logger.info(f"Saved manual nutrition entry for '{recipe_name}' with ID {inquiry_id}")
        return inquiry_id
    except Exception as e:
        conn.rollback()
        logger.error(f"Error saving nutrition entry: {e}")
        raise
    finally:
        conn.close()


def get_macro_trends(user_id: str = "anonymous", days: int = 30) -> Dict[str, Any]:
    records = get_nutrition_history(user_id=user_id, limit=100, days=days)
    if not records:
        return {"avg": {}, "total": {}, "count": 0}

    total = {
        "calories": sum(r["calories"] for r in records),
        "protein": sum(r["protein"] for r in records),
        "carbs": sum(r["carbs"] for r in records),
        "fat": sum(r["fat"] for r in records),
    }
    count = len(records)
    avg = {k: round(v / count, 1) for k, v in total.items()}
    return {"avg": avg, "total": total, "count": count}


def delete_nutrition_record(record_id: int) -> bool:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM nutrition_records WHERE id = ?", (record_id,))
        cursor.execute(
            """
            DELETE FROM nutrition_inquiries
            WHERE id NOT IN (SELECT inquiry_id FROM nutrition_records)
            """
        )
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Error deleting nutrition record {record_id}: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()
