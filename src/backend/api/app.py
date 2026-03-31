"""
REST API Routes for Shipping Fee Calculator
Flask app setup and all endpoints
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys

# Add parent directory to path to import backend modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shipping_calc import ShippingCalculator
from fee_analyzer import FeeAnalyzer

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize calculator and analyzer
calculator = ShippingCalculator()
analyzer = FeeAnalyzer()


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'Shipping Fee Calculator'})


@app.route('/api/calculator/shipping', methods=['POST'])
def calculate_shipping():
    """
    Calculate shipping cost
    
    Expected JSON:
    {
        "weight_kg": 1.5,
        "zone": "zone_1",
        "origin": [latitude, longitude],
        "destination": [latitude, longitude],
        "product_category": "electronics"
    }
    """
    try:
        data = request.get_json()
        
        # Use provided weight or estimate from category
        if 'weight_kg' in data:
            weight = data['weight_kg']
        else:
            weight = calculator.estimate_weight(
                data.get('product_category', 'default'),
                data.get('item_count', 1)
            )
        
        # Use provided zone or calculate from coordinates
        if 'zone' in data:
            zone = data['zone']
        elif 'origin' in data and 'destination' in data:
            distance = calculator.calculate_distance(
                tuple(data['origin']),
                tuple(data['destination'])
            )
            zone = calculator.determine_zone(distance)
        else:
            zone = 'zone_2'  # Default
        
        result = calculator.calculate_shipping(weight, zone)
        
        return jsonify({
            'success': True,
            'data': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/analyzer/breakdown', methods=['POST'])
def analyze_fees():
    """
    Analyze and break down all costs
    
    Expected JSON:
    {
        "product_price": 99.99,
        "shipping_fee": 15.00,
        "handling_charge": 2.50,
        "platform_fee_rate": 0.025,
        "tax_rate": 0.10,
        "apply_tax": true
    }
    """
    try:
        data = request.get_json()
        
        # Create analyzer with custom rates if provided
        custom_analyzer = FeeAnalyzer(
            platform_fee_rate=data.get('platform_fee_rate', 0.025),
            tax_rate=data.get('tax_rate', 0.10)
        )
        
        breakdown = custom_analyzer.analyze_costs(
            product_price=float(data['product_price']),
            shipping_fee=float(data['shipping_fee']),
            handling_charge=float(data.get('handling_charge', 0)),
            apply_tax=data.get('apply_tax', True)
        )
        
        impact = custom_analyzer.get_fee_impact_analysis(breakdown)
        
        return jsonify({
            'success': True,
            'breakdown': breakdown.to_dict(),
            'impact_analysis': impact
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/calculator/full-estimate', methods=['POST'])
def full_estimate():
    """
    Complete shipping fee estimate combining both calculator and analyzer
    
    Expected JSON:
    {
        "product_price": 99.99,
        "product_category": "electronics",
        "origin": [latitude, longitude],
        "destination": [latitude, longitude],
        "apply_tax": true
    }
    """
    try:
        data = request.get_json()
        
        # Calculate shipping
        weight = calculator.estimate_weight(
            data.get('product_category', 'default'),
            data.get('item_count', 1)
        )
        
        distance = calculator.calculate_distance(
            tuple(data['origin']),
            tuple(data['destination'])
        )
        zone = calculator.determine_zone(distance)
        
        shipping_result = calculator.calculate_shipping(weight, zone)
        
        # Analyze fees
        breakdown = analyzer.analyze_costs(
            product_price=float(data['product_price']),
            shipping_fee=shipping_result['total_shipping'],
            apply_tax=data.get('apply_tax', True)
        )
        
        impact = analyzer.get_fee_impact_analysis(breakdown)
        
        return jsonify({
            'success': True,
            'shipping': shipping_result,
            'breakdown': breakdown.to_dict(),
            'impact_analysis': impact,
            'distance_km': round(distance, 2),
            'zone': zone
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/calculator/zones', methods=['GET'])
def get_zones():
    """Get all available shipping zones"""
    try:
        zones = calculator.get_all_zones()
        return jsonify({
            'success': True,
            'zones': zones
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/calculator/compare-alternatives', methods=['POST'])
def compare_alternatives():
    """
    Compare current shipping option with alternatives
    
    Expected JSON:
    {
        "product_price": 99.99,
        "current_shipping": 15.00,
        "alternatives": [10.00, 20.00, 25.00]
    }
    """
    try:
        data = request.get_json()
        
        # Create baseline breakdown
        baseline = analyzer.analyze_costs(
            product_price=float(data['product_price']),
            shipping_fee=float(data['current_shipping']),
            apply_tax=True
        )
        
        comparisons = []
        for alt_shipping in data.get('alternatives', []):
            comparison = analyzer.compare_alternatives(
                baseline,
                float(alt_shipping)
            )
            comparisons.append(comparison)
        
        return jsonify({
            'success': True,
            'baseline': baseline.to_dict(),
            'comparisons': comparisons
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/calculator/estimate', methods=['GET'])
def quick_estimate():
    """
    Quick estimate without POST data (for testing)
    Query parameters: product_price, shipping_fee
    """
    try:
        product_price = float(request.args.get('product_price', 50.0))
        shipping_fee = float(request.args.get('shipping_fee', 10.0))
        
        breakdown = analyzer.analyze_costs(product_price, shipping_fee)
        impact = analyzer.get_fee_impact_analysis(breakdown)
        
        return jsonify({
            'success': True,
            'breakdown': breakdown.to_dict(),
            'impact_analysis': impact
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


if __name__ == '__main__':
    app.run(debug=True, port=5000)
