#!/usr/bin/env python3
"""
Quick verification script to test all backend modules
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'backend'))

def test_shipping_calculator():
    """Test shipping calculator module"""
    print("\n📦 Testing ShippingCalculator...")
    from shipping_calc import ShippingCalculator
    
    calc = ShippingCalculator()
    
    # Test distance calculation
    distance = calc.calculate_distance((37.7749, -122.4194), (34.0522, -118.2437))
    assert distance > 500, f"Expected distance > 500km, got {distance}"
    print(f"  ✓ Distance calculation: {distance:.1f} km (SF to LA)")
    
    # Test zone determination
    assert calc.determine_zone(50) == 'zone_1'
    assert calc.determine_zone(300) == 'zone_2'
    assert calc.determine_zone(1200) == 'zone_3'
    print("  ✓ Zone determination working")
    
    # Test weight estimation
    weight = calc.estimate_weight('electronics', 2)
    assert weight > 0, "Weight should be positive"
    print(f"  ✓ Weight estimation: {weight} kg")
    
    # Test shipping calculation
    result = calc.calculate_shipping(1.0, 'zone_1')
    assert result['total_shipping'] > 0
    print(f"  ✓ Shipping calculation: {result}")
    
    return True


def test_fee_analyzer():
    """Test fee analyzer module"""
    print("\n💰 Testing FeeAnalyzer...")
    from fee_analyzer import FeeAnalyzer
    
    analyzer = FeeAnalyzer()
    
    # Test platform fee
    fee = analyzer.calculate_platform_fee(100.0)
    assert fee == 2.5, f"Expected 2.5, got {fee}"
    print("  ✓ Platform fee calculation")
    
    # Test tax calculation
    tax = analyzer.calculate_tax(100.0, 10.0)
    assert tax == 11.0, f"Expected 11.0, got {tax}"
    print("  ✓ Tax calculation")
    
    # Test cost breakdown
    breakdown = analyzer.analyze_costs(99.99, 15.00, 2.50)
    assert breakdown.total_cost > 99.99
    print(f"  ✓ Cost breakdown: ${breakdown.total_cost:.2f}")
    
    # Test impact analysis
    impact = analyzer.get_fee_impact_analysis(breakdown)
    assert 'total_fees' in impact
    print(f"  ✓ Impact analysis: {impact['fee_percentage_of_total']}% fees")
    
    return True


def test_ml_predictor():
    """Test ML predictor module"""
    print("\n🤖 Testing MLPredictor...")
    from ml_predictor import MLPredictor, PredictionInput
    
    predictor = MLPredictor()
    
    # Test input preparation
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
    
    # Test prediction
    output = predictor.predict(input_data)
    assert 0 <= output.abandonment_probability <= 1
    assert output.risk_level in ['low', 'medium', 'high', 'critical']
    assert len(output.recommended_alternatives) > 0
    print(f"  ✓ Prediction: {output.risk_level} risk")
    print(f"  ✓ Abandonment probability: {output.abandonment_probability:.2%}")
    print(f"  ✓ Generated {len(output.recommended_alternatives)} alternatives")
    
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("🚀 Shipping Fee Calculator - Backend Verification")
    print("=" * 60)
    
    try:
        test_shipping_calculator()
        test_fee_analyzer()
        test_ml_predictor()
        
        print("\n" + "=" * 60)
        print("✅ All backend modules verified successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Start API server: python3 src/backend/api/app.py")
        print("  2. Test API: curl http://localhost:5000/api/health")
        print("=" * 60)
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
