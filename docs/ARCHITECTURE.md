# Technical Architecture

## System Overview

### Phase 1: Quick Wins Architecture

```
User Input (Product, Postal Code)
    ↓
Shipping Cost Calculator
    ├─ Distance calculation (geopy)
    ├─ Weight estimation
    ├─ Zone lookup
    └─ Rate calculation
    ↓
Fee Breakdown
    ├─ Product cost
    ├─ Shipping fee
    ├─ Handling charge
    ├─ Platform fee
    └─ Tax estimation
    ↓
Cost-to-Value Analysis
    └─ Warning if fees > 30% of product
    ↓
Display to User (HTML/React component)
```

### Phase 2: ML Prediction Model Architecture

```
Historical Data (Cart abandonment, shipping rates, patterns)
    ↓
Feature Engineering
    ├─ Geographic features (distance, region risk)
    ├─ Product features (weight, category, value)
    ├─ User features (purchase history, price sensitivity)
    └─ Temporal features (day, season, promotions)
    ↓
ML Model Training (XGBoost)
    ├─ Shipping fee prediction
    ├─ Abandonment probability
    └─ Price sensitivity scoring
    ↓
Inference Engine
    └─ Real-time predictions at checkout
    ↓
Recommendation Engine
    ├─ Alternative shipping options
    ├─ Bundle suggestions
    └─ Discount recommendations
```

## Data Flow

### Backend

- **shipping_calc.py**: Core calculation engine
- **fee_analyzer.py**: Financial breakdown & analysis
- **ml_predictor.py**: ML model management
- **api/**: REST endpoints for frontend

### Frontend

- **HTML/React components**: User-facing UI
- **calculator.html**: Shipping cost calculator
- **fee_breakdown.html**: Cost breakdown dashboard

### Data

- **shipping_rates.csv**: Vendor rate tables
- **cart_abandon.csv**: Historical abandonment patterns
- **ml_training/**: Training datasets for models

## Integration Points

1. **E-commerce Platform Integration**
   - Product catalog API
   - Cart/checkout endpoints
   - User location detection

2. **Shipping Provider APIs**
   - FedEx/UPS/DHL rate APIs
   - Delivery time estimates
   - Zone lookups

3. **Analytics**
   - Conversion tracking
   - Abandonment triggers
   - Fee impact analysis
