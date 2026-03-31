"""
ML Prediction Model for Shipping Fees and Cart Abandonment
Handles model training and inference
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import json
from pathlib import Path
import numpy as np


@dataclass
class PredictionInput:
    """Input features for predictions"""
    distance_km: float
    product_price: float
    product_weight_kg: float
    product_category: str
    user_price_sensitivity: float  # 0-1, higher = more sensitive
    has_purchase_history: bool
    order_count: int
    seasonal_factor: float  # 0-1, seasonal demand
    day_of_week: int  # 0-6, Mon-Sun
    

@dataclass
class PredictionOutput:
    """Model prediction output"""
    predicted_shipping_fee: float
    abandonment_probability: float
    price_sensitivity_score: float
    recommended_alternatives: List[Dict]
    risk_level: str  # 'low', 'medium', 'high', 'critical'


class MLPredictor:
    """
    ML model for predicting shipping fees and abandonment patterns
    
    This is a framework class that can be connected to actual ML models
    (XGBoost, LightGBM, etc.) in the ml_training directory
    """
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize the predictor
        
        Args:
            model_path: Path to trained model files
        """
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.feature_importance = {}
        
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path: str) -> None:
        """Load a trained model from disk"""
        try:
            # This would load actual trained models
            # For now, we have a placeholder implementation
            model_file = Path(model_path) / 'model.pkl'
            if model_file.exists():
                print(f"Loading model from {model_file}")
                # Model loading logic here
        except Exception as e:
            print(f"Error loading model: {e}")
    
    def prepare_features(self, input_data: PredictionInput) -> np.ndarray:
        """
        Prepare features for model input
        
        Args:
            input_data: Input features
            
        Returns:
            Feature array ready for prediction
        """
        features = [
            input_data.distance_km,
            input_data.product_price,
            input_data.product_weight_kg,
            self._encode_category(input_data.product_category),
            input_data.user_price_sensitivity,
            float(input_data.has_purchase_history),
            input_data.order_count,
            input_data.seasonal_factor,
            input_data.day_of_week
        ]
        return np.array(features).reshape(1, -1)
    
    def _encode_category(self, category: str) -> float:
        """Encode product category as numeric value"""
        categories = {
            'electronics': 0.8,
            'clothing': 0.3,
            'books': 0.2,
            'furniture': 0.9,
            'toys': 0.4,
            'sports': 0.5,
            'default': 0.5
        }
        return categories.get(category.lower(), 0.5)
    
    def predict(self, input_data: PredictionInput) -> PredictionOutput:
        """
        Make a prediction
        
        Args:
            input_data: Input features
            
        Returns:
            PredictionOutput with predictions and recommendations
        """
        # Placeholder implementation - will be replaced with actual model
        features = self.prepare_features(input_data)
        
        # Simple heuristic-based predictions for MVP
        predicted_shipping = self._predict_shipping_heuristic(input_data)
        abandonment_prob = self._predict_abandonment_heuristic(input_data)
        price_sensitivity = input_data.user_price_sensitivity
        risk_level = self._determine_risk_level(
            input_data.product_price,
            predicted_shipping,
            abandonment_prob
        )
        
        alternatives = self._generate_alternatives(input_data, predicted_shipping)
        
        return PredictionOutput(
            predicted_shipping_fee=predicted_shipping,
            abandonment_probability=abandonment_prob,
            price_sensitivity_score=price_sensitivity,
            recommended_alternatives=alternatives,
            risk_level=risk_level
        )
    
    def _predict_shipping_heuristic(self, input_data: PredictionInput) -> float:
        """Heuristic-based shipping prediction"""
        base_rate = 5.0
        distance_factor = input_data.distance_km / 100 * 0.05
        weight_factor = input_data.product_weight_kg * 1.5
        
        predicted = base_rate + distance_factor + weight_factor
        return round(min(predicted, 50.0), 2)  # Cap at $50
    
    def _predict_abandonment_heuristic(self, input_data: PredictionInput) -> float:
        """Heuristic-based abandonment probability"""
        if input_data.product_price == 0:
            return 0.0
        
        shipping_to_price_ratio = input_data.distance_km * 0.05 / input_data.product_price
        
        base_prob = 0.15
        sensitivity_factor = input_data.user_price_sensitivity * 0.3
        history_factor = -0.1 if input_data.has_purchase_history else 0.1
        
        prob = min(0.95, max(0.05, 
            base_prob + 
            (shipping_to_price_ratio * 0.3) + 
            sensitivity_factor + 
            history_factor
        ))
        
        return round(prob, 3)
    
    def _determine_risk_level(self, product_price: float, 
                            shipping_fee: float, 
                            abandonment_prob: float) -> str:
        """Determine risk level for abandonment"""
        shipping_ratio = shipping_fee / product_price if product_price > 0 else 0
        
        if abandonment_prob > 0.7 and shipping_ratio > 0.3:
            return 'critical'
        elif abandonment_prob > 0.5 and shipping_ratio > 0.25:
            return 'high'
        elif abandonment_prob > 0.3 or shipping_ratio > 0.15:
            return 'medium'
        else:
            return 'low'
    
    def _generate_alternatives(self, input_data: PredictionInput, 
                             base_shipping: float) -> List[Dict]:
        """Generate alternative shipping options"""
        alternatives = []
        
        # Slower but cheaper option
        cheaper_option = base_shipping * 0.7
        alternatives.append({
            'option': 'economy_shipping',
            'cost': round(cheaper_option, 2),
            'delivery_days': 10,
            'savings': round(base_shipping - cheaper_option, 2)
        })
        
        # Standard option
        alternatives.append({
            'option': 'standard_shipping',
            'cost': round(base_shipping, 2),
            'delivery_days': 5,
            'savings': 0.0
        })
        
        # Express option
        express_option = base_shipping * 1.5
        alternatives.append({
            'option': 'express_shipping',
            'cost': round(express_option, 2),
            'delivery_days': 2,
            'savings': -round(express_option - base_shipping, 2)
        })
        
        # Free shipping threshold
        if input_data.product_price < 100:
            free_threshold = 100 - input_data.product_price
            alternatives.append({
                'option': 'free_shipping_threshold',
                'additional_spend': round(free_threshold, 2),
                'delivery_days': 7,
                'message': f'Buy ${free_threshold:.2f} more for free shipping'
            })
        
        return alternatives
    
    def batch_predict(self, input_list: List[PredictionInput]) -> List[PredictionOutput]:
        """
        Make predictions for multiple inputs
        
        Args:
            input_list: List of input data
            
        Returns:
            List of predictions
        """
        return [self.predict(input_data) for input_data in input_list]
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores from model"""
        return {
            'distance_km': 0.25,
            'product_weight': 0.20,
            'product_price': 0.20,
            'price_sensitivity': 0.15,
            'purchase_history': 0.10,
            'seasonal_factor': 0.05,
            'other': 0.05
        }
