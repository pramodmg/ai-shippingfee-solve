"""
Fee Analyzer and Cost Breakdown Engine
Handles itemized cost breakdown and cost-to-value analysis
"""

from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class CostBreakdown:
    """Model for cost breakdown"""
    product_price: float
    shipping_fee: float
    handling_charge: float
    platform_fee: float
    tax: float
    total_cost: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'product_price': self.product_price,
            'shipping_fee': self.shipping_fee,
            'handling_charge': self.handling_charge,
            'platform_fee': self.platform_fee,
            'tax': self.tax,
            'total_cost': self.total_cost
        }


class FeeAnalyzer:
    """Analyzes and breaks down e-commerce fees"""
    
    DEFAULT_PLATFORM_FEE_RATE = 0.025  # 2.5%
    DEFAULT_TAX_RATE = 0.10  # 10%
    
    def __init__(self, platform_fee_rate: float = DEFAULT_PLATFORM_FEE_RATE,
                 tax_rate: float = DEFAULT_TAX_RATE):
        """
        Initialize fee analyzer
        
        Args:
            platform_fee_rate: Platform fee as percentage (0.025 = 2.5%)
            tax_rate: Tax rate as percentage (0.10 = 10%)
        """
        self.platform_fee_rate = platform_fee_rate
        self.tax_rate = tax_rate
    
    def calculate_platform_fee(self, product_price: float) -> float:
        """Calculate platform fee (e.g., payment processing)"""
        return round(product_price * self.platform_fee_rate, 2)
    
    def calculate_tax(self, product_price: float, shipping_fee: float) -> float:
        """
        Calculate tax on product and shipping
        
        Args:
            product_price: Price of product
            shipping_fee: Shipping cost
            
        Returns:
            Tax amount
        """
        taxable_amount = product_price + shipping_fee
        return round(taxable_amount * self.tax_rate, 2)
    
    def analyze_costs(self, 
                     product_price: float,
                     shipping_fee: float,
                     handling_charge: float = 0.0,
                     apply_tax: bool = True) -> CostBreakdown:
        """
        Analyze and break down all costs
        
        Args:
            product_price: Original product price
            shipping_fee: Shipping cost
            handling_charge: Handling charge (separate from shipping)
            apply_tax: Whether to apply tax
            
        Returns:
            CostBreakdown object with all costs
        """
        platform_fee = self.calculate_platform_fee(product_price)
        
        if apply_tax:
            tax = self.calculate_tax(product_price, shipping_fee)
        else:
            tax = 0.0
        
        total = (product_price + shipping_fee + handling_charge + 
                platform_fee + tax)
        
        return CostBreakdown(
            product_price=product_price,
            shipping_fee=shipping_fee,
            handling_charge=handling_charge,
            platform_fee=platform_fee,
            tax=tax,
            total_cost=round(total, 2)
        )
    
    def get_fee_impact_analysis(self, breakdown: CostBreakdown) -> Dict:
        """
        Analyze the impact of fees on total cost
        
        Args:
            breakdown: CostBreakdown object
            
        Returns:
            Dictionary with fee impact metrics
        """
        total_fees = (breakdown.shipping_fee + breakdown.handling_charge + 
                     breakdown.platform_fee + breakdown.tax)
        
        fee_percentage = round((total_fees / breakdown.total_cost * 100), 1)
        shipping_percentage = round((breakdown.shipping_fee / breakdown.product_price * 100), 1)
        
        return {
            'total_fees': total_fees,
            'fee_percentage_of_total': fee_percentage,
            'shipping_percentage_of_product': shipping_percentage,
            'cost_multiplier': round(breakdown.total_cost / breakdown.product_price, 2),
            'warnings': self._generate_warnings(breakdown)
        }
    
    def _generate_warnings(self, breakdown: CostBreakdown) -> list:
        """Generate cost warnings based on breakdown"""
        warnings = []
        
        shipping_percentage = (breakdown.shipping_fee / breakdown.product_price * 100)
        if shipping_percentage > 30:
            warnings.append({
                'type': 'high_shipping',
                'message': f'Shipping is {shipping_percentage:.0f}% of product price!',
                'severity': 'high'
            })
        elif shipping_percentage > 20:
            warnings.append({
                'type': 'elevated_shipping',
                'message': f'Shipping adds {shipping_percentage:.0f}% to cost',
                'severity': 'medium'
            })
        
        total_fees_percentage = ((breakdown.shipping_fee + breakdown.handling_charge + 
                                breakdown.platform_fee + breakdown.tax) / 
                               breakdown.total_cost * 100)
        if total_fees_percentage > 40:
            warnings.append({
                'type': 'high_total_fees',
                'message': f'Total fees are {total_fees_percentage:.0f}% of final price',
                'severity': 'high'
            })
        
        cost_increase = breakdown.total_cost - breakdown.product_price
        if cost_increase > breakdown.product_price * 0.5:
            warnings.append({
                'type': 'cost_explosion',
                'message': f'Final cost is {breakdown.total_cost / breakdown.product_price:.1f}x the product price',
                'severity': 'critical'
            })
        
        return warnings
    
    def compare_alternatives(self, breakdown: CostBreakdown, 
                            alternative_shipping: float) -> Dict:
        """
        Compare current cost with alternative shipping option
        
        Args:
            breakdown: Current cost breakdown
            alternative_shipping: Alternative shipping cost
            
        Returns:
            Comparison metrics
        """
        alt_breakdown = self.analyze_costs(
            breakdown.product_price,
            alternative_shipping,
            0,
            True
        )
        
        savings = breakdown.total_cost - alt_breakdown.total_cost
        savings_percentage = round((savings / breakdown.total_cost * 100), 1)
        
        return {
            'original_total': breakdown.total_cost,
            'alternative_total': alt_breakdown.total_cost,
            'savings': round(max(0, savings), 2),
            'savings_percentage': max(0, savings_percentage),
            'alternative_shipping': alternative_shipping
        }
