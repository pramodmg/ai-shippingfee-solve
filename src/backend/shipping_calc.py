"""
Shipping Cost Calculator Engine
Handles distance-based calculations, zone lookup, and rate determination
"""

import math
from typing import Dict, Tuple, Optional
import csv
from pathlib import Path


class ShippingCalculator:
    """Core shipping cost calculation engine"""
    
    def __init__(self, rates_file: Optional[str] = None):
        """
        Initialize the calculator with shipping rates
        
        Args:
            rates_file: Path to CSV file containing shipping rates
        """
        self.rates = {}
        self.zone_coordinates = {}
        if rates_file:
            self.load_rates(rates_file)
        else:
            self._set_default_rates()
    
    def load_rates(self, rates_file: str) -> None:
        """Load shipping rates from CSV file"""
        try:
            with open(rates_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    zone = row['zone']
                    self.rates[zone] = {
                        'base_rate': float(row['base_rate']),
                        'per_kg': float(row['per_kg']),
                        'handling_fee': float(row['handling_fee']),
                        'region': row.get('region', 'unknown')
                    }
        except FileNotFoundError:
            print(f"Warning: Rates file {rates_file} not found. Using default rates.")
            self._set_default_rates()
    
    def _set_default_rates(self) -> None:
        """Set default shipping rates for demo purposes"""
        self.rates = {
            'zone_1': {
                'base_rate': 5.00,
                'per_kg': 0.50,
                'handling_fee': 1.50,
                'region': 'local'
            },
            'zone_2': {
                'base_rate': 8.00,
                'per_kg': 0.75,
                'handling_fee': 2.00,
                'region': 'regional'
            },
            'zone_3': {
                'base_rate': 12.00,
                'per_kg': 1.00,
                'handling_fee': 2.50,
                'region': 'national'
            },
            'zone_4': {
                'base_rate': 18.00,
                'per_kg': 1.50,
                'handling_fee': 3.00,
                'region': 'international'
            }
        }
    
    def calculate_distance(self, origin: Tuple[float, float], 
                         destination: Tuple[float, float]) -> float:
        """
        Calculate distance between two coordinates using Haversine formula
        
        Args:
            origin: (latitude, longitude) of origin
            destination: (latitude, longitude) of destination
            
        Returns:
            Distance in kilometers
        """
        lat1, lon1 = origin
        lat2, lon2 = destination
        
        R = 6371  # Earth's radius in km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2) ** 2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlon/2) ** 2)
        
        c = 2 * math.asin(math.sqrt(a))
        return R * c
    
    def determine_zone(self, distance_km: float) -> str:
        """
        Determine shipping zone based on distance
        
        Args:
            distance_km: Distance in kilometers
            
        Returns:
            Zone identifier
        """
        if distance_km <= 100:
            return 'zone_1'
        elif distance_km <= 500:
            return 'zone_2'
        elif distance_km <= 1500:
            return 'zone_3'
        else:
            return 'zone_4'
    
    def estimate_weight(self, product_category: str, item_count: int = 1) -> float:
        """
        Estimate product weight based on category
        
        Args:
            product_category: Product category name
            item_count: Number of items
            
        Returns:
            Estimated weight in kg
        """
        category_weights = {
            'electronics': 0.5,
            'clothing': 0.3,
            'books': 0.4,
            'furniture': 5.0,
            'toys': 0.2,
            'sports': 1.0,
            'default': 0.5
        }
        base_weight = category_weights.get(product_category.lower(), 0.5)
        return base_weight * item_count
    
    def calculate_shipping(self, weight_kg: float, zone: str, 
                         handling_included: bool = True) -> Dict[str, float]:
        """
        Calculate shipping cost breakdown
        
        Args:
            weight_kg: Product weight in kg
            zone: Shipping zone
            handling_included: Whether to include handling fee
            
        Returns:
            Dictionary with shipping cost breakdown
        """
        if zone not in self.rates:
            zone = 'zone_3'  # Default to national
        
        rate_info = self.rates[zone]
        
        shipping_cost = rate_info['base_rate'] + (weight_kg * rate_info['per_kg'])
        handling_fee = rate_info['handling_fee'] if handling_included else 0
        
        return {
            'shipping': round(shipping_cost, 2),
            'handling': round(handling_fee, 2),
            'zone': zone,
            'weight_kg': weight_kg,
            'total_shipping': round(shipping_cost + handling_fee, 2)
        }
    
    def get_all_zones(self) -> Dict[str, Dict]:
        """Get all available shipping zones and rates"""
        return self.rates.copy()
