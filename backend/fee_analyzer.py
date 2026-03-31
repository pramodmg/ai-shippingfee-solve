"""
Fee Breakdown Analyzer - Phase 1 Quick Win
Provides detailed analysis of fees and cost-to-value warnings
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class RiskLevel(Enum):
    """Cost-to-value risk assessment levels"""
    LOW = "low"  # Fees < 15% of product
    MODERATE = "moderate"  # Fees 15-30% of product
    HIGH = "high"  # Fees 30-50% of product
    CRITICAL = "critical"  # Fees > 50% of product


@dataclass
class FeeBreakdown:
    """Detailed fee breakdown with analysis"""
    product_price: float
    shipping_fee: float
    handling_fee: float
    platform_fee: float
    tax: float
    total_cost: float
    risk_level: RiskLevel
    fee_impact_percent: float
    warnings: List[str]


class FeeAnalyzer:
    """Analyzes fees and generates cost-to-value warnings"""
    
    # Thresholds for warnings
    LOW_THRESHOLD = 15  # 15% fee impact
    MODERATE_THRESHOLD = 30  # 30% fee impact
    HIGH_THRESHOLD = 50  # 50% fee impact
    
    def analyze_fees(
        self,
        product_price: float,
        shipping_fee: float,
        handling_fee: float,
        platform_fee: float,
        tax: float,
    ) -> FeeBreakdown:
        """
        Comprehensive fee analysis with risk assessment
        
        Args:
            product_price: Product base price
            shipping_fee: Calculated shipping cost
            handling_fee: Handling charges
            platform_fee: Platform service fee
            tax: Sales tax
            
        Returns:
            FeeBreakdown object with analysis
        """
        
        total_cost = product_price + shipping_fee + handling_fee + platform_fee + tax
        total_fees = shipping_fee + handling_fee + platform_fee + tax
        
        # Calculate fee impact percentage
        fee_impact_percent = (total_fees / product_price) * 100
        
        # Determine risk level
        risk_level = self._assess_risk_level(fee_impact_percent)
        
        # Generate warnings
        warnings = self._generate_warnings(
            product_price, shipping_fee, handling_fee, 
            platform_fee, tax, fee_impact_percent
        )
        
        return FeeBreakdown(
            product_price=product_price,
            shipping_fee=shipping_fee,
            handling_fee=handling_fee,
            platform_fee=platform_fee,
            tax=tax,
            total_cost=total_cost,
            risk_level=risk_level,
            fee_impact_percent=fee_impact_percent,
            warnings=warnings,
        )
    
    def _assess_risk_level(self, fee_impact_percent: float) -> RiskLevel:
        """Assess cost-to-value risk based on fee impact"""
        if fee_impact_percent < self.LOW_THRESHOLD:
            return RiskLevel.LOW
        elif fee_impact_percent < self.MODERATE_THRESHOLD:
            return RiskLevel.MODERATE
        elif fee_impact_percent < self.HIGH_THRESHOLD:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _generate_warnings(
        self,
        product_price: float,
        shipping_fee: float,
        handling_fee: float,
        platform_fee: float,
        tax: float,
        fee_impact_percent: float,
    ) -> List[str]:
        """Generate actionable warnings for user"""
        warnings = []
        
        # High shipping cost warning
        if shipping_fee > product_price * 0.4:
            warnings.append(
                f"⚠️  Shipping costs (${shipping_fee:.2f}) exceed 40% of product price"
            )
        
        # Moderate fee impact warning
        if fee_impact_percent > self.MODERATE_THRESHOLD:
            warnings.append(
                f"📌 Total fees add ${(shipping_fee + handling_fee + platform_fee):.2f} "
                f"({fee_impact_percent:.1f}%) to your purchase"
            )
        
        # High fee impact critical warning
        if fee_impact_percent > self.HIGH_THRESHOLD:
            warnings.append(
                f"🚨 CRITICAL: Fees exceed 50% of product price. "
                f"Consider alternative shipping options or products."
            )
        
        # Handling fee specific warning
        if handling_fee > 3.00:
            warnings.append(
                f"ℹ️  Handling fee of ${handling_fee:.2f} is higher than typical"
            )
        
        # Platform fee warning
        if platform_fee > product_price * 0.10:
            warnings.append(
                f"ℹ️  Platform fee (${platform_fee:.2f}) exceeds 10% of product price"
            )
        
        return warnings
    
    def get_cost_breakdown_summary(
        self,
        breakdown: FeeBreakdown,
    ) -> Dict[str, any]:
        """
        Generate a summary for display
        
        Returns:
            Dictionary with formatted cost information
        """
        return {
            "items": [
                {"label": "Product Price", "value": f"${breakdown.product_price:.2f}", "percent": 100},
                {"label": "Shipping", "value": f"${breakdown.shipping_fee:.2f}", 
                 "percent": (breakdown.shipping_fee / breakdown.product_price) * 100},
                {"label": "Handling", "value": f"${breakdown.handling_fee:.2f}", 
                 "percent": (breakdown.handling_fee / breakdown.product_price) * 100},
                {"label": "Platform Fee", "value": f"${breakdown.platform_fee:.2f}", 
                 "percent": (breakdown.platform_fee / breakdown.product_price) * 100},
                {"label": "Tax", "value": f"${breakdown.tax:.2f}", 
                 "percent": (breakdown.tax / breakdown.product_price) * 100},
            ],
            "totals": {
                "product": breakdown.product_price,
                "fees_and_tax": (
                    breakdown.shipping_fee + 
                    breakdown.handling_fee + 
                    breakdown.platform_fee + 
                    breakdown.tax
                ),
                "total": breakdown.total_cost,
            },
            "risk_assessment": {
                "level": breakdown.risk_level.value.upper(),
                "fee_impact_percent": round(breakdown.fee_impact_percent, 1),
                "warnings": breakdown.warnings,
            },
            "affordability_score": self._calculate_affordability_score(breakdown),
        }
    
    def _calculate_affordability_score(self, breakdown: FeeBreakdown) -> Dict:
        """
        Calculate customer affordability score
        Higher score = more affordable
        """
        # Base score: 100 points
        score = 100
        
        # Deduct based on fee impact
        if breakdown.fee_impact_percent > self.MODERATE_THRESHOLD:
            score -= min(30, breakdown.fee_impact_percent - self.MODERATE_THRESHOLD)
        
        if breakdown.fee_impact_percent > self.HIGH_THRESHOLD:
            score -= min(50, breakdown.fee_impact_percent - self.HIGH_THRESHOLD)
        
        score = max(0, score)
        
        # Determine message
        if score >= 80:
            message = "Very Affordable"
        elif score >= 60:
            message = "Reasonably Affordable"
        elif score >= 40:
            message = "Moderate Price Shock"
        else:
            message = "High Price Shock"
        
        return {
            "score": int(score),
            "message": message,
            "recommendation": self._get_affordability_recommendation(score, breakdown),
        }
    
    def _get_affordability_recommendation(
        self, 
        score: int, 
        breakdown: FeeBreakdown
    ) -> str:
        """Get recommendation based on affordability score"""
        if score >= 80:
            return "Proceed with purchase"
        elif score >= 60:
            return "Good value, fees are reasonable"
        elif score >= 40:
            return "Consider slower shipping or alternative products"
        else:
            return "High risk of not completing purchase at this price"


# Example usage
if __name__ == "__main__":
    analyzer = FeeAnalyzer()
    
    # Example analysis
    breakdown = analyzer.analyze_fees(
        product_price=79.99,
        shipping_fee=12.50,
        handling_fee=2.50,
        platform_fee=4.00,
        tax=7.20,
    )
    
    summary = analyzer.get_cost_breakdown_summary(breakdown)
    
    print("\n=== COST BREAKDOWN ANALYSIS ===")
    print(f"\nProduct Cost Breakdown:")
    for item in summary["items"]:
        print(f"  {item['label']:<20} {item['value']:<10} ({item['percent']:>5.1f}%)")
    
    print(f"\n\nCost Summary:")
    print(f"  Product:          ${summary['totals']['product']:.2f}")
    print(f"  Fees & Tax:       ${summary['totals']['fees_and_tax']:.2f}")
    print(f"  TOTAL:            ${summary['totals']['total']:.2f}")
    
    print(f"\n\nAffordability Assessment:")
    risk = summary["risk_assessment"]
    print(f"  Risk Level:       {risk['level']}")
    print(f"  Fee Impact:       {risk['fee_impact_percent']:.1f}% of product price")
    print(f"  Affordability:    {summary['affordability_score']['message']}")
    print(f"  Score:            {summary['affordability_score']['score']}/100")
    
    if risk["warnings"]:
        print(f"\n  Warnings:")
        for warning in risk["warnings"]:
            print(f"    {warning}")
    
    print(f"\n  Recommendation:   {summary['affordability_score']['recommendation']}")
