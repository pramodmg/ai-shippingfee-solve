"""
Shipping Cost Calculator - Phase 1 Quick Win
Calculates shipping fees based on product weight, destination, and base rates
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
from enum import Enum
import math


class ShippingZone(Enum):
    """US Shipping zones for rate calculation"""
    LOCAL = 1  # Same city
    REGIONAL = 2  # Same state
    NATIONAL = 3  # Same country
    INTERNATIONAL = 4


@dataclass
class Product:
    """Product information for shipping calculation"""
    name: str
    weight_lbs: float  # Weight in pounds
    dimensions_inches: Tuple[float, float, float]  # Length x Width x Height
    base_price: float
    
    @property
    def cubic_feet(self) -> float:
        """Calculate cubic feet for dimensional weight"""
        length, width, height = self.dimensions_inches
        return (length * width * height) / 1728  # 1728 cubic inches = 1 cubic foot


@dataclass
class ShippingAddress:
    """Shipping destination address"""
    postal_code: str
    state: str
    country: str = "US"
    is_residential: bool = True


class ShippingCalculator:
    """Core shipping cost calculation engine"""
    
    # Base rates per pound by zone (in USD)
    BASE_RATES = {
        ShippingZone.LOCAL: 0.50,
        ShippingZone.REGIONAL: 0.75,
        ShippingZone.NATIONAL: 1.00,
        ShippingZone.INTERNATIONAL: 2.50,
    }
    
    # Dimensional weight factor (1 pound per 166 cubic inches)
    DIM_WEIGHT_DIVISOR = 166
    
    # Additional fees
    HANDLING_FEE = 2.50
    RESIDENTIAL_SURCHARGE = 2.00
    FRAGILE_SURCHARGE = 3.00
    OVERSIZED_SURCHARGE = 5.00  # Items > 36" longest side
    
    def __init__(self):
        """Initialize calculator with default rates"""
        self.base_rates = self.BASE_RATES.copy()
    
    def calculate_shipping_fee(
        self,
        product: Product,
        address: ShippingAddress,
        is_fragile: bool = False,
        origin_postal_code: str = "10001",  # Default: NYC
    ) -> Dict:
        """
        Calculate comprehensive shipping costs
        
        Args:
            product: Product information
            address: Destination address
            is_fragile: Whether product needs fragile handling
            origin_postal_code: Origin postal code
            
        Returns:
            Dictionary with cost breakdown
        """
        
        # Step 1: Determine zone based on destination
        zone = self._determine_zone(origin_postal_code, address.postal_code)
        
        # Step 2: Calculate billable weight (actual vs dimensional)
        billable_weight = self._calculate_billable_weight(product)
        
        # Step 3: Calculate base shipping cost
        base_cost = billable_weight * self.base_rates[zone]
        
        # Step 4: Add surcharges
        surcharges = self._calculate_surcharges(
            product, address, is_fragile
        )
        
        # Step 5: Calculate handling fee
        handling_fee = self.HANDLING_FEE
        
        # Total shipping cost
        total_shipping = base_cost + surcharges + handling_fee
        
        return {
            "base_shipping": round(base_cost, 2),
            "surcharges": round(surcharges, 2),
            "handling_fee": handling_fee,
            "total_shipping": round(total_shipping, 2),
            "zone": zone.name,
            "billable_weight": round(billable_weight, 2),
            "breakdown": {
                "base_rate_per_lb": self.base_rates[zone],
                "residential_surcharge": (
                    self.RESIDENTIAL_SURCHARGE if address.is_residential else 0
                ),
                "fragile_surcharge": (
                    self.FRAGILE_SURCHARGE if is_fragile else 0
                ),
                "oversized_surcharge": (
                    self._get_oversized_surcharge(product)
                ),
            }
        }
    
    def calculate_total_cost(
        self,
        product: Product,
        address: ShippingAddress,
        is_fragile: bool = False,
        platform_fee_percent: float = 0.05,  # 5% platform fee
        tax_rate: float = 0.08,  # 8% sales tax
    ) -> Dict:
        """
        Calculate total checkout cost including all fees
        
        Args:
            product: Product information
            address: Destination address
            is_fragile: Whether product needs fragile handling
            platform_fee_percent: Platform fee as percentage of product price
            tax_rate: Sales tax rate
            
        Returns:
            Dictionary with complete cost breakdown
        """
        
        shipping_info = self.calculate_shipping_fee(
            product, address, is_fragile
        )
        
        # Platform fee (on product only)
        platform_fee = product.base_price * platform_fee_percent
        
        # Tax (on product + shipping)
        taxable_amount = product.base_price + shipping_info["total_shipping"]
        tax = taxable_amount * tax_rate
        
        # Total cost
        total_cost = (
            product.base_price +
            shipping_info["total_shipping"] +
            platform_fee +
            tax
        )
        
        # Calculate fee impact percentage
        fee_impact = (
            (shipping_info["total_shipping"] + platform_fee) / 
            product.base_price * 100
        )
        
        return {
            "product_price": product.base_price,
            "shipping": shipping_info,
            "platform_fee": round(platform_fee, 2),
            "tax": round(tax, 2),
            "total_cost": round(total_cost, 2),
            "fee_impact_percent": round(fee_impact, 1),
            "cost_breakdown": {
                "product": product.base_price,
                "shipping": round(shipping_info["total_shipping"], 2),
                "platform_fee": round(platform_fee, 2),
                "tax": round(tax, 2),
            }
        }
    
    def _determine_zone(self, origin_zip: str, dest_zip: str) -> ShippingZone:
        """
        Determine shipping zone based on postal codes
        Simplified version - can be enhanced with ZIP code database
        """
        if origin_zip == dest_zip:
            return ShippingZone.LOCAL
        if origin_zip[:3] == dest_zip[:3]:  # Same region
            return ShippingZone.REGIONAL
        return ShippingZone.NATIONAL
    
    def _calculate_billable_weight(self, product: Product) -> float:
        """Calculate billable weight (actual vs dimensional weight, whichever is greater)"""
        dim_weight = product.cubic_feet / (1.0 / self.DIM_WEIGHT_DIVISOR)
        return max(product.weight_lbs, dim_weight)
    
    def _calculate_surcharges(
        self,
        product: Product,
        address: ShippingAddress,
        is_fragile: bool,
    ) -> float:
        """Calculate all applicable surcharges"""
        surcharges = 0.0
        
        if address.is_residential:
            surcharges += self.RESIDENTIAL_SURCHARGE
        
        if is_fragile:
            surcharges += self.FRAGILE_SURCHARGE
        
        surcharges += self._get_oversized_surcharge(product)
        
        return surcharges
    
    def _get_oversized_surcharge(self, product: Product) -> float:
        """Calculate oversized item surcharge"""
        longest_side = max(product.dimensions_inches)
        if longest_side > 36:
            return self.OVERSIZED_SURCHARGE
        return 0.0


# Example usage
if __name__ == "__main__":
    calc = ShippingCalculator()
    
    # Example product
    product = Product(
        name="Wireless Headphones",
        weight_lbs=0.5,
        dimensions_inches=(6, 4, 2),
        base_price=79.99,
    )
    
    # Example address
    address = ShippingAddress(
        postal_code="90210",
        state="CA",
        is_residential=True,
    )
    
    # Calculate shipping
    result = calc.calculate_total_cost(product, address)
    
    print("\n=== SHIPPING COST BREAKDOWN ===")
    print(f"Product Price:        ${result['product_price']:.2f}")
    print(f"Shipping:             ${result['shipping']['total_shipping']:.2f}")
    print(f"Platform Fee (5%):    ${result['platform_fee']:.2f}")
    print(f"Tax (8%):             ${result['tax']:.2f}")
    print(f"{'─' * 35}")
    print(f"TOTAL COST:           ${result['total_cost']:.2f}")
    print(f"\nFee Impact:           {result['fee_impact_percent']:.1f}% of product price")
    print(f"Shipping Zone:        {result['shipping']['zone']}")
