"""
Test suite for shipping calculator and fee analyzer
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'backend'))

from shipping_calc import ShippingCalculator
from fee_analyzer import FeeAnalyzer
from ml_predictor import MLPredictor, PredictionInput


class TestShippingCalculator(unittest.TestCase):
    """Test cases for ShippingCalculator"""
    
    def setUp(self):
        self.calc = ShippingCalculator()
    
    def test_distance_calculation(self):
        """Test Haversine distance calculation"""
        # San Francisco to Los Angeles (approx 559 km)
        origin = (37.7749, -122.4194)
        destination = (34.0522, -118.2437)
        distance = self.calc.calculate_distance(origin, destination)
        
        # Should be around 559 km, allow 10% margin
        self.assertGreater(distance, 500)
        self.assertLess(distance, 610)
    
    def test_zone_determination(self):
        """Test shipping zone determination"""
        self.assertEqual(self.calc.determine_zone(50), 'zone_1')
        self.assertEqual(self.calc.determine_zone(300), 'zone_2')
        self.assertEqual(self.calc.determine_zone(1000), 'zone_3')
        self.assertEqual(self.calc.determine_zone(2000), 'zone_4')
    
    def test_weight_estimation(self):
        """Test product weight estimation"""
        electronics_weight = self.calc.estimate_weight('electronics')
        furniture_weight = self.calc.estimate_weight('furniture')
        
        self.assertGreater(furniture_weight, electronics_weight)
        
        # Test with multiple items
        multi_weight = self.calc.estimate_weight('electronics', 3)
        self.assertAlmostEqual(multi_weight, electronics_weight * 3)
    
    def test_shipping_calculation(self):
        """Test shipping cost calculation"""
        result = self.calc.calculate_shipping(1.0, 'zone_1')
        
        self.assertIn('shipping', result)
        self.assertIn('handling', result)
        self.assertIn('total_shipping', result)
        self.assertGreater(result['total_shipping'], 0)
    
    def test_zone_rates(self):
        """Test that higher zones have higher rates"""
        zone1 = self.calc.calculate_shipping(1.0, 'zone_1')
        zone4 = self.calc.calculate_shipping(1.0, 'zone_4')
        
        self.assertLess(zone1['total_shipping'], zone4['total_shipping'])


class TestFeeAnalyzer(unittest.TestCase):
    """Test cases for FeeAnalyzer"""
    
    def setUp(self):
        self.analyzer = FeeAnalyzer()
    
    def test_platform_fee_calculation(self):
        """Test platform fee calculation"""
        fee = self.analyzer.calculate_platform_fee(100.0)
        self.assertEqual(fee, 2.5)  # 2.5% of 100
    
    def test_tax_calculation(self):
        """Test tax calculation"""
        tax = self.analyzer.calculate_tax(100.0, 10.0)
        # 10% tax on (100 + 10)
        self.assertEqual(tax, 11.0)
    
    def test_cost_breakdown(self):
        """Test cost breakdown analysis"""
        breakdown = self.analyzer.analyze_costs(
            product_price=100.0,
            shipping_fee=15.0,
            handling_charge=2.0,
            apply_tax=True
        )
        
        self.assertEqual(breakdown.product_price, 100.0)
        self.assertEqual(breakdown.shipping_fee, 15.0)
        self.assertEqual(breakdown.handling_charge, 2.0)
        self.assertGreater(breakdown.total_cost, 100.0)
        self.assertGreater(breakdown.tax, 0)
    
    def test_fee_impact_analysis(self):
        """Test fee impact analysis"""
        breakdown = self.analyzer.analyze_costs(100.0, 30.0)
        impact = self.analyzer.get_fee_impact_analysis(breakdown)
        
        self.assertIn('total_fees', impact)
        self.assertIn('fee_percentage_of_total', impact)
        self.assertIn('warnings', impact)
        self.assertGreater(impact['fee_percentage_of_total'], 0)
    
    def test_high_shipping_warning(self):
        """Test that high shipping generates warning"""
        breakdown = self.analyzer.analyze_costs(50.0, 25.0)  # 50% shipping
        impact = self.analyzer.get_fee_impact_analysis(breakdown)
        
        warnings = impact['warnings']
        self.assertGreater(len(warnings), 0)
        self.assertTrue(any(w['type'] == 'high_shipping' for w in warnings))
    
    def test_compare_alternatives(self):
        """Test alternative shipping comparison"""
        breakdown = self.analyzer.analyze_costs(100.0, 20.0)
        comparison = self.analyzer.compare_alternatives(breakdown, 10.0)
        
        self.assertLess(comparison['alternative_total'], comparison['original_total'])
        self.assertGreater(comparison['savings'], 0)


class TestMLPredictor(unittest.TestCase):
    """Test cases for MLPredictor"""
    
    def setUp(self):
        self.predictor = MLPredictor()
    
    def test_feature_preparation(self):
        """Test feature preparation"""
        input_data = PredictionInput(
            distance_km=200,
            product_price=99.99,
            product_weight_kg=1.0,
            product_category='electronics',
            user_price_sensitivity=0.7,
            has_purchase_history=True,
            order_count=5,
            seasonal_factor=0.8,
            day_of_week=2
        )
        
        features = self.predictor.prepare_features(input_data)
        self.assertEqual(features.shape[1], 9)
    
    def test_shipping_prediction(self):
        """Test shipping fee prediction"""
        input_data = PredictionInput(
            distance_km=500,
            product_price=50.0,
            product_weight_kg=2.0,
            product_category='electronics',
            user_price_sensitivity=0.5,
            has_purchase_history=True,
            order_count=10,
            seasonal_factor=0.5,
            day_of_week=2
        )
        
        output = self.predictor.predict(input_data)
        
        self.assertGreater(output.predicted_shipping_fee, 0)
        self.assertLess(output.predicted_shipping_fee, 100)
    
    def test_abandonment_prediction(self):
        """Test abandonment probability prediction"""
        input_data = PredictionInput(
            distance_km=100,
            product_price=100.0,
            product_weight_kg=1.0,
            product_category='electronics',
            user_price_sensitivity=0.2,
            has_purchase_history=True,
            order_count=20,
            seasonal_factor=0.5,
            day_of_week=2
        )
        
        output = self.predictor.predict(input_data)
        
        self.assertGreaterEqual(output.abandonment_probability, 0)
        self.assertLessEqual(output.abandonment_probability, 1)
    
    def test_risk_determination(self):
        """Test risk level determination"""
        input_data = PredictionInput(
            distance_km=1000,
            product_price=10.0,
            product_weight_kg=5.0,
            product_category='furniture',
            user_price_sensitivity=0.9,
            has_purchase_history=False,
            order_count=0,
            seasonal_factor=0.5,
            day_of_week=2
        )
        
        output = self.predictor.predict(input_data)
        
        self.assertIn(output.risk_level, ['low', 'medium', 'high', 'critical'])
    
    def test_alternatives_generation(self):
        """Test alternative generation"""
        input_data = PredictionInput(
            distance_km=200,
            product_price=99.99,
            product_weight_kg=1.0,
            product_category='electronics',
            user_price_sensitivity=0.5,
            has_purchase_history=True,
            order_count=5,
            seasonal_factor=0.5,
            day_of_week=2
        )
        
        output = self.predictor.predict(input_data)
        
        self.assertGreater(len(output.recommended_alternatives), 0)
        self.assertTrue(all('cost' in alt or 'additional_spend' in alt 
                          for alt in output.recommended_alternatives))


if __name__ == '__main__':
    unittest.main()
