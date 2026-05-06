"""
Model Accuracy Tracking System
Tracks performance metrics for all AI models in the system
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
from pathlib import Path

class AccuracyTracker:
    def __init__(self):
        self.metrics_file = Path("model_accuracy.json")
        self.metrics = self.load_metrics()
    
    def load_metrics(self) -> Dict[str, Any]:
        """Load existing metrics from file"""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            "recipe_generation": {
                "total_requests": 0,
                "successful_generations": 0,
                "avg_confidence": 0,
                "recent_scores": []
            },
            "health_analysis": {
                "total_requests": 0,
                "successful_analyses": 0,
                "avg_confidence": 0,
                "recent_scores": []
            },
            "shopping_comparison": {
                "total_requests": 0,
                "successful_comparisons": 0,
                "avg_confidence": 0,
                "recent_scores": []
            },
            "intent_classification": {
                "total_requests": 0,
                "correct_classifications": 0,
                "avg_confidence": 0,
                "recent_scores": []
            },
            "bill_parsing": {
                "total_requests": 0,
                "successful_parses": 0,
                "avg_ocr_confidence": 0,
                "avg_items_extracted": 0
            }
        }
    
    def save_metrics(self):
        """Save metrics to file"""
        try:
            with open(self.metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            print(f"Failed to save metrics: {e}")
    
    def track_recipe_generation(self, success: bool, confidence: float = None):
        """Track recipe generation performance"""
        model = "recipe_generation"
        self.metrics[model]["total_requests"] += 1
        
        if success:
            self.metrics[model]["successful_generations"] += 1
        
        if confidence is not None:
            scores = self.metrics[model]["recent_scores"]
            scores.append(confidence)
            # Keep only last 50 scores
            if len(scores) > 50:
                scores.pop(0)
            self.metrics[model]["avg_confidence"] = sum(scores) / len(scores)
        
        self.save_metrics()
    
    def track_health_analysis(self, success: bool, confidence: float = None):
        """Track health analysis performance"""
        model = "health_analysis"
        self.metrics[model]["total_requests"] += 1
        
        if success:
            self.metrics[model]["successful_analyses"] += 1
        
        if confidence is not None:
            scores = self.metrics[model]["recent_scores"]
            scores.append(confidence)
            if len(scores) > 50:
                scores.pop(0)
            self.metrics[model]["avg_confidence"] = sum(scores) / len(scores)
        
        self.save_metrics()
    
    def track_shopping_comparison(self, success: bool, confidence: float = None):
        """Track shopping comparison performance"""
        model = "shopping_comparison"
        self.metrics[model]["total_requests"] += 1
        
        if success:
            self.metrics[model]["successful_comparisons"] += 1
        
        if confidence is not None:
            scores = self.metrics[model]["recent_scores"]
            scores.append(confidence)
            if len(scores) > 50:
                scores.pop(0)
            self.metrics[model]["avg_confidence"] = sum(scores) / len(scores)
        
        self.save_metrics()
    
    def track_intent_classification(self, correct: bool, confidence: float = None):
        """Track intent classification performance"""
        model = "intent_classification"
        self.metrics[model]["total_requests"] += 1
        
        if correct:
            self.metrics[model]["correct_classifications"] += 1
        
        if confidence is not None:
            scores = self.metrics[model]["recent_scores"]
            scores.append(confidence)
            if len(scores) > 50:
                scores.pop(0)
            self.metrics[model]["avg_confidence"] = sum(scores) / len(scores)
        
        self.save_metrics()
    
    def track_bill_parsing(self, success: bool, ocr_confidence: float = None, items_extracted: int = 0):
        """Track bill parsing performance"""
        model = "bill_parsing"
        self.metrics[model]["total_requests"] += 1
        
        if success:
            self.metrics[model]["successful_parses"] += 1
        
        if ocr_confidence is not None:
            # Update rolling average
            current_avg = self.metrics[model]["avg_ocr_confidence"]
            total_requests = self.metrics[model]["total_requests"]
            self.metrics[model]["avg_ocr_confidence"] = (
                (current_avg * (total_requests - 1) + ocr_confidence) / total_requests
            )
        
        if items_extracted > 0:
            current_avg = self.metrics[model]["avg_items_extracted"]
            total_requests = self.metrics[model]["total_requests"]
            self.metrics[model]["avg_items_extracted"] = (
                (current_avg * (total_requests - 1) + items_extracted) / total_requests
            )
        
        self.save_metrics()
    
    def get_model_accuracy(self, model_name: str) -> Dict[str, Any]:
        """Get accuracy metrics for a specific model"""
        if model_name not in self.metrics:
            return {"error": f"Model {model_name} not found"}
        
        model_data = self.metrics[model_name]
        
        # Calculate success rate
        total = model_data.get("total_requests", 0)
        if total == 0:
            return {"error": "No data available"}
        
        success_keys = {
            "recipe_generation": "successful_generations",
            "health_analysis": "successful_analyses", 
            "shopping_comparison": "successful_comparisons",
            "intent_classification": "correct_classifications",
            "bill_parsing": "successful_parses"
        }
        
        success_key = success_keys.get(model_name)
        success_count = model_data.get(success_key, 0) if success_key else 0
        success_rate = (success_count / total) * 100
        
        result = {
            "model": model_name,
            "total_requests": total,
            "success_rate": round(success_rate, 1),
            "avg_confidence": model_data.get("avg_confidence", 0)
        }
        
        # Add model-specific metrics
        if model_name == "bill_parsing":
            result["avg_ocr_confidence"] = model_data.get("avg_ocr_confidence", 0)
            result["avg_items_extracted"] = model_data.get("avg_items_extracted", 0)
        
        return result
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get all model accuracy metrics"""
        print(f"🔍 Loading metrics from file: {self.metrics_file}")
        print(f"🔍 Current metrics: {self.metrics}")
        
        all_metrics = {
            "timestamp": datetime.now().isoformat(),
            "models": {name: self.get_model_accuracy(name) for name in self.metrics.keys()}
        }
        
        print(f"🔍 Returning all metrics: {all_metrics}")
        return all_metrics

# Global instance
accuracy_tracker = AccuracyTracker()
