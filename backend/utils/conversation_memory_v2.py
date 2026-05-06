"""
Enhanced Conversation Memory System v2
Optimized database schema and clear output formatting
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

class ConversationMemoryV2:
    def __init__(self, db_path: str = "conversations_v2.db"):
        self.db_path = Path(db_path)
        self.init_db()
    
    def init_db(self):
        """Initialize enhanced conversation database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Enhanced conversations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                intent TEXT,
                entities TEXT,
                context_summary TEXT,
                user_preferences TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                response_time_ms INTEGER,
                satisfaction_score INTEGER DEFAULT NULL,
                conversation_quality TEXT DEFAULT 'good'
            )
        ''')
        
        # Enhanced user profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                preferences TEXT,
                dietary_restrictions TEXT,
                favorite_foods TEXT,
                allergies TEXT,
                cooking_skill TEXT DEFAULT 'beginner',
                family_size INTEGER DEFAULT 1,
                cuisine_preferences TEXT,
                spice_tolerance TEXT DEFAULT 'medium',
                time_constraints TEXT,
                budget_level TEXT DEFAULT 'medium',
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                total_conversations INTEGER DEFAULT 0,
                avg_satisfaction REAL DEFAULT 0.0
            )
        ''')
        
        # Conversation context table for better tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_context (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER,
                context_type TEXT,
                context_data TEXT,
                confidence REAL,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id)
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_user_time ON conversations (user_id, timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations (session_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_profile_id ON user_profile (user_id)')
        
        conn.commit()
        conn.close()
    
    def store_conversation(self, user_id: str, session_id: str, query: str, 
                          response: str, intent: str = None, entities: Dict = None, 
                          context_summary: str = None, user_preferences: Dict = None,
                          response_time_ms: int = None):
        """Store conversation with enhanced tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations 
            (user_id, session_id, query, response, intent, entities, 
             context_summary, user_preferences, response_time_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, session_id, query, response, intent,
            json.dumps(entities or {}), 
            context_summary or '',
            json.dumps(user_preferences or {}),
            response_time_ms
        ))
        
        conversation_id = cursor.lastrowid
        
        # Update user stats
        cursor.execute('''
            UPDATE user_profile 
            SET total_conversations = total_conversations + 1,
                last_updated = CURRENT_TIMESTAMP
            WHERE user_id = ?
        ''', (user_id,))
        
        if cursor.rowcount == 0:
            # Create user profile if doesn't exist
            cursor.execute('''
                INSERT INTO user_profile (user_id, total_conversations)
                VALUES (?, 1)
            ''', (user_id,))
        
        conn.commit()
        conn.close()
        
        return conversation_id
    
    def get_conversation_history(self, user_id: str, limit: int = 10, 
                                days: int = 30) -> List[Dict]:
        """Get enhanced conversation history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, query, response, intent, entities, context_summary,
                   user_preferences, timestamp, response_time_ms, satisfaction_score,
                   conversation_quality
            FROM conversations 
            WHERE user_id = ? 
              AND timestamp >= datetime('now', ? || ' days')
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (user_id, f"-{days}", limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'query': row[1],
                'response': row[2],
                'intent': row[3],
                'entities': json.loads(row[4]) if row[4] else {},
                'context_summary': row[5],
                'user_preferences': json.loads(row[6]) if row[6] else {},
                'timestamp': row[7],
                'response_time_ms': row[8],
                'satisfaction_score': row[9],
                'conversation_quality': row[10]
            })
        
        return history
    
    def get_user_profile(self, user_id: str) -> Dict:
        """Get enhanced user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, email, preferences, dietary_restrictions, favorite_foods, 
                   allergies, cooking_skill, family_size, cuisine_preferences,
                   spice_tolerance, time_constraints, budget_level, last_updated,
                   total_conversations, avg_satisfaction
            FROM user_profile WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'name': row[0],
                'email': row[1],
                'preferences': json.loads(row[2]) if row[2] else {},
                'dietary_restrictions': json.loads(row[3]) if row[3] else [],
                'favorite_foods': json.loads(row[4]) if row[4] else [],
                'allergies': json.loads(row[5]) if row[5] else [],
                'cooking_skill': row[6] or 'beginner',
                'family_size': row[7] or 1,
                'cuisine_preferences': json.loads(row[8]) if row[8] else [],
                'spice_tolerance': row[9] or 'medium',
                'time_constraints': json.loads(row[10]) if row[10] else [],
                'budget_level': row[11] or 'medium',
                'last_updated': row[12],
                'total_conversations': row[13] or 0,
                'avg_satisfaction': row[14] or 0.0
            }
        
        return {}
    
    def update_user_profile(self, user_id: str, profile_data: Dict):
        """Update enhanced user profile"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_profile 
            (user_id, name, email, preferences, dietary_restrictions, favorite_foods, 
             allergies, cooking_skill, family_size, cuisine_preferences, spice_tolerance,
             time_constraints, budget_level, last_updated, total_conversations, avg_satisfaction)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            profile_data.get('name'),
            profile_data.get('email'),
            json.dumps(profile_data.get('preferences', {})),
            json.dumps(profile_data.get('dietary_restrictions', [])),
            json.dumps(profile_data.get('favorite_foods', [])),
            json.dumps(profile_data.get('allergies', [])),
            profile_data.get('cooking_skill', 'beginner'),
            profile_data.get('family_size', 1),
            json.dumps(profile_data.get('cuisine_preferences', [])),
            profile_data.get('spice_tolerance', 'medium'),
            json.dumps(profile_data.get('time_constraints', [])),
            profile_data.get('budget_level', 'medium'),
            datetime.now().isoformat(),
            profile_data.get('total_conversations', 0),
            profile_data.get('avg_satisfaction', 0.0)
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

    def format_conversation_summary(self, user_id: str) -> Dict:
        """Generate clear conversation summary for display"""
        history = self.get_conversation_history(user_id, limit=20)
        profile = self.get_user_profile(user_id)
        
        # Analyze conversation patterns
        intents = [conv['intent'] for conv in history if conv['intent']]
        intent_counts = {}
        for intent in intents:
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        # Calculate response times
        response_times = [conv['response_time_ms'] for conv in history if conv['response_time_ms']]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Extract key topics
        all_foods = []
        for conv in history:
            foods = conv['entities'].get('foods', [])
            all_foods.extend(foods)
        
        food_counts = {}
        for food in all_foods:
            food_counts[food] = food_counts.get(food, 0) + 1
        
        return {
            'user_profile': {
                'name': profile.get('name', 'User'),
                'cooking_skill': profile.get('cooking_skill', 'beginner'),
                'family_size': profile.get('family_size', 1),
                'total_conversations': profile.get('total_conversations', 0),
                'avg_satisfaction': profile.get('avg_satisfaction', 0.0),
                'dietary_restrictions': profile.get('dietary_restrictions', []),
                'favorite_foods': profile.get('favorite_foods', [])[:5]  # Top 5
            },
            'conversation_stats': {
                'total_conversations': len(history),
                'avg_response_time_ms': round(avg_response_time, 0),
                'most_common_intents': sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:3],
                'most_mentioned_foods': sorted(food_counts.items(), key=lambda x: x[1], reverse=True)[:5],
                'recent_activity': [conv['timestamp'] for conv in history[:5]]
            },
            'recent_conversations': [
                {
                    'query': conv['query'][:100] + '...' if len(conv['query']) > 100 else conv['query'],
                    'intent': conv['intent'],
                    'timestamp': conv['timestamp'],
                    'quality': conv['conversation_quality']
                }
                for conv in history[:5]
            ]
        }
    
    def get_contextual_prompt(self, user_id: str, current_query: str) -> str:
        """Generate enhanced contextual prompt"""
        summary = self.format_conversation_summary(user_id)
        profile = summary['user_profile']
        stats = summary['conversation_stats']
        
        prompt_parts = [
            "You are an intelligent AI kitchen assistant with advanced memory and contextual awareness.",
            f"User: {profile['name']} (ID: {user_id})",
            "",
            "=== USER PROFILE ===",
            f"Cooking Skill: {profile['cooking_skill']}",
            f"Family Size: {profile['family_size']} people",
            f"Total Conversations: {profile['total_conversations']}",
        ]
        
        # Add dietary information
        if profile['dietary_restrictions']:
            prompt_parts.append(f"Dietary Restrictions: {', '.join(profile['dietary_restrictions'])}")
        
        if profile['favorite_foods']:
            prompt_parts.append(f"Favorite Foods: {', '.join(profile['favorite_foods'])}")
        
        # Add conversation statistics
        prompt_parts.extend([
            "",
            "=== CONVERSATION CONTEXT ===",
            f"Recent Topics: {', '.join([intent for intent, count in stats['most_common_intents']])}",
            f"Response Time: {stats['avg_response_time_ms']}ms average",
        ])
        
        # Add recent conversation snippets
        if stats['recent_activity']:
            prompt_parts.append("")
            prompt_parts.append("=== RECENT CONVERSATIONS ===")
            for conv in summary['recent_conversations'][:3]:
                prompt_parts.append(f"- {conv['query']} ({conv['intent']}) - {conv['timestamp']}")
        
        prompt_parts.extend([
            "",
            "=== CURRENT QUERY ===",
            current_query,
            "",
            "=== ENHANCED INSTRUCTIONS ===",
            "1. Use the user's profile and conversation history for personalized responses",
            "2. Reference previous conversations and learned preferences",
            "3. Adapt responses to their cooking skill level and family size",
            "4. Consider dietary restrictions and favorite foods",
            "5. Maintain conversation continuity and context",
            "6. Avoid repetitive generic responses",
            "7. Provide specific, actionable recommendations based on history"
        ])
        
        return "\n".join(prompt_parts)

# Global instance
conversation_memory_v2 = ConversationMemoryV2()
