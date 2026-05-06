from datetime import datetime, timedelta

# Days before expiry by default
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
    "egg":10
}

DEFAULT_EXPIRY_DAYS = 7


def calculate_expiry(item_name: str, stored_on: datetime):
    days = PERISHABILITY_RULES.get(item_name.lower(), DEFAULT_EXPIRY_DAYS)
    expiry_date = stored_on + timedelta(days=days)
    return expiry_date, days
