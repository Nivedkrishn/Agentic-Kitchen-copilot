"""
Conversation Memory System
Stores and retrieves user conversation history for context-aware responses
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

class ConversationMemory:
    def __init__(self, db_path: str = "conversations.db"):
        self.db_path = Path(db_path)
        self.init_db()
    
    def init_db(self):
        """Initialize conversation database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                intent TEXT,
                entities TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                context_data TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                user_id TEXT PRIMARY KEY,
                preferences TEXT,
                dietary_restrictions TEXT,
                favorite_foods TEXT,
                allergies TEXT,
                cooking_skill TEXT,
                family_size INTEGER,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def store_conversation(self, user_id: str, session_id: str, query: str, 
                          response: str, intent: str = None, entities: Dict = None, 
                          context_data: Dict = None):
        """Store a conversation turn"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations 
            (user_id, session_id, query, response, intent, entities, context_data)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, session_id, query, response, intent,
            json.dumps(entities or {}), json.dumps(context_data or {})
        ))
        
        conn.commit()
        conn.close()
    
    def get_conversation_history(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get recent conversation history for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT query, response, intent, entities, timestamp, context_data
            FROM conversations 
            WHERE user_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (user_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'query': row[0],
                'response': row[1],
                'intent': row[2],
                'entities': json.loads(row[3]) if row[3] else {},
                'timestamp': row[4],
                'context_data': json.loads(row[5]) if row[5] else {}
            })
        
        return history
    
    def get_user_profile(self, user_id: str) -> Dict:
        """Get user profile and preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT preferences, dietary_restrictions, favorite_foods, 
                   allergies, cooking_skill, family_size, last_updated
            FROM user_profile WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'preferences': json.loads(row[0]) if row[0] else {},
                'dietary_restrictions': json.loads(row[1]) if row[1] else [],
                'favorite_foods': json.loads(row[2]) if row[2] else [],
                'allergies': json.loads(row[3]) if row[3] else [],
                'cooking_skill': row[4],
                'family_size': row[5],
                'last_updated': row[6]
            }
        
        return {}
    
    def update_user_profile(self, user_id: str, profile_data: Dict):
        """Update user profile with learned preferences"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_profile 
            (user_id, preferences, dietary_restrictions, favorite_foods, 
             allergies, cooking_skill, family_size, last_updated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            json.dumps(profile_data.get('preferences', {})),
            json.dumps(profile_data.get('dietary_restrictions', [])),
            json.dumps(profile_data.get('favorite_foods', [])),
            json.dumps(profile_data.get('allergies', [])),
            profile_data.get('cooking_skill', 'beginner'),
            profile_data.get('family_size', 1),
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def extract_context_from_conversation(self, user_id: str) -> Dict:
        """Extract context clues from conversation history"""
        history = self.get_conversation_history(user_id, limit=20)
        profile = self.get_user_profile(user_id)
        
        context = {
            'recent_topics': [],
            'mentioned_foods': [],
            'dietary_patterns': [],
            'cooking_preferences': {},
            'conversation_summary': []
        }
        
        # Analyze conversation history for patterns
        for conv in history:
            # Extract mentioned foods
            if conv.get('entities'):
                foods = conv['entities'].get('foods', [])
                context['mentioned_foods'].extend(foods)
            
            # Track recent topics
            if conv.get('intent'):
                context['recent_topics'].append(conv['intent'])
            
            # Add to conversation summary
            context['conversation_summary'].append({
                'query': conv['query'][:100] + '...' if len(conv['query']) > 100 else conv['query'],
                'timestamp': conv['timestamp']
            })
        
        # Remove duplicates and limit
        context['mentioned_foods'] = list(set(context['mentioned_foods']))[-10:]
        context['recent_topics'] = list(set(context['recent_topics']))[-5:]
        
        # Add profile information
        context.update(profile)
        
        return context
    
    def get_contextual_prompt(self, user_id: str, current_query: str) -> str:
        """Generate a context-aware prompt for the current query"""
        context = self.extract_context_from_conversation(user_id)
        
        prompt_parts = [
            "You are a helpful AI kitchen assistant with memory and context awareness.",
            f"Current user ID: {user_id}",
            "",
            "=== USER CONTEXT ==="
        ]
        
        # Add user profile information
        if context.get('favorite_foods'):
            prompt_parts.append(f"Favorite foods: {', '.join(context['favorite_foods'])}")
        
        if context.get('dietary_restrictions'):
            prompt_parts.append(f"Dietary restrictions: {', '.join(context['dietary_restrictions'])}")
        
        if context.get('allergies'):
            prompt_parts.append(f"Allergies: {', '.join(context['allergies'])}")
        
        if context.get('cooking_skill'):
            prompt_parts.append(f"Cooking skill level: {context['cooking_skill']}")
        
        if context.get('family_size'):
            prompt_parts.append(f"Family size: {context['family_size']} people")
        
        # Add recent conversation context
        if context.get('recent_topics'):
            prompt_parts.append(f"Recent conversation topics: {', '.join(context['recent_topics'])}")
        
        if context.get('mentioned_foods'):
            prompt_parts.append(f"Recently mentioned foods: {', '.join(context['mentioned_foods'])}")
        
        # Add recent conversation summary
        if context.get('conversation_summary'):
            prompt_parts.append("")
            prompt_parts.append("=== RECENT CONVERSATIONS ===")
            for conv in context['conversation_summary'][-3:]:  # Last 3 conversations
                prompt_parts.append(f"- {conv['query']} ({conv['timestamp']})")
        
        prompt_parts.extend([
            "",
            "=== CURRENT QUERY ===",
            current_query,
            "",
            "=== INSTRUCTIONS ===",
            "1. Use the user's context and preferences to provide personalized responses",
            "2. Reference previous conversations when relevant",
            "3. Avoid giving the same generic response for different questions",
            "4. Consider their dietary restrictions and allergies",
            "5. Adapt recommendations to their cooking skill level",
            "6. Consider family size when suggesting recipes",
            "7. Be consistent with their stated preferences"
        ])
        
        return "\n".join(prompt_parts)

# Global instance
conversation_memory = ConversationMemory()
