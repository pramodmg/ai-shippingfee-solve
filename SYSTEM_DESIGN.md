# System Architecture Diagram

## User Journey

```text
┌─────────────────────────────────────────────────────────────┐
│                    CUSTOMER JOURNEY                         │
└─────────────────────────────────────────────────────────────┘

1. EARLY TRANSPARENCY (Before Checkout)
   ├─ Customer sees product: $99.99
   ├─ Enters zip code
   ├─ 🎯 CALCULATOR triggers
   ├─ Gets shipping estimate: $15.00
   ├─ Sees TOTAL: $131.94 (with tax & fees)
   └─ Sees WARNING: "Shipping is 15% of product!"

2. INTELLIGENT ANALYSIS
   ├─ Cost breakdown displayed:
   │  ├─ Product: $99.99 (75.7%)
   │  ├─ Shipping: $15.00
   │  ├─ Fees: $2.50
   │  ├─ Tax: $11.95
   │  └─ TOTAL: $131.94
   │
   ├─ Risk Assessment (Behind scenes)
   │  ├─ Abandonment probability: 25%
   │  ├─ Risk level: LOW
   │  └─ Recommendation: Show alternatives
   │
   └─ Alternatives Offered:
      ├─ Economy (5 days): $10.00 (-$5 savings!)
      ├─ Standard (3 days): $15.00 (Current)
      └─ Express (1 day): $22.00

3. PURCHASE DECISION
   ├─ Customer makes informed choice
   ├─ No surprise at checkout ✅
   └─ Cart completion increases! 📈
```

---

## System Architecture

```text
┌────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                │
│                   React Calculator                              │
│                  ShippingCalculator.jsx                         │
└────────────────────────┬─────────────────────────────────────────┘
                         │
                    HTTP API Calls
                    (JSON)
                         │
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                     FLASK API SERVER                            │
│                    src/backend/api/app.py                       │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ 7 REST Endpoints:                                        │ │
│  │ • GET    /api/health                                     │ │
│  │ • POST   /api/calculator/shipping                        │ │
│  │ • POST   /api/analyzer/breakdown                         │ │
│  │ • POST   /api/calculator/full-estimate                   │ │
│  │ • GET    /api/calculator/zones                           │ │
│  │ • POST   /api/calculator/compare-alternatives            │ │
│  │ • GET    /api/calculator/estimate                        │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────┬──────────────┬──────────────┬──────────────────────────┘
         │              │              │
         ▼              ▼              ▼
    ┌─────────┐  ┌──────────────┐  ┌─────────────┐
    │Shipping │  │    Fee       │  │      ML     │
    │ Calc    │  │   Analyzer   │  │  Predictor  │
    └─────────┘  └──────────────┘  └─────────────┘
```

---

## Shipping Calculation Flow

```text
USER INPUT
├─ Product Price: $99.99
├─ Category: electronics
├─ Origin Zip: 94102 (SF)
└─ Destination Zip: 90210 (LA)
        │
        ▼
SHIPPING_CALC.PY
├─ Estimate Weight
│  └─ electronics = 0.5 kg × qty
│
├─ Calculate Distance
│  ├─ Get coordinates from zip
│  ├─ Apply Haversine formula
│  └─ Result: 559 km
│
├─ Determine Zone
│  ├─ 559 km > 500 km
│  └─ Zone: zone_2 (Regional)
│
└─ Calculate Shipping
   ├─ Base rate: $8.00
   ├─ + Weight cost: 0.5 × $0.75 = $0.375
   ├─ Subtotal: $8.375
   ├─ Handling: $2.00
   └─ TOTAL: $10.375 → $10.38
        │
        ▼
FEE_ANALYZER.PY
├─ Platform Fee: $99.99 × 2.5% = $2.50
├─ Subtotal: $99.99 + $10.38 + $2.50 = $112.87
├─ Tax (10%): $112.87 × 10% = $11.29
├─ TOTAL COST: $124.16
│
└─ Impact Analysis
   ├─ Shipping % of product: 10.4%
   ├─ Total fees %: 12.8%
   ├─ Cost multiplier: 1.24x
   └─ Warnings: [NONE - looks good!]
        │
        ▼
JSON RESPONSE to Frontend
```

---

## Fee Breakdown Component

```text
COST BREAKDOWN
┌─────────────────────────────────┐
│ Product Price      $99.99  (75%) │
│ Shipping Fee       $10.38  (08%) │
│ Handling Charge     $0.00  (00%) │
│ Platform Fee        $2.50  (02%) │
│ Tax                $11.29  (09%) │
├─────────────────────────────────┤
│ TOTAL COST        $124.16 (100%)│
└─────────────────────────────────┘

IMPACT METRICS
┌─────────────────────────────────┐
│ Total Fees: $24.17 (19.5%)      │
│ Shipping % of Product: 10.4%    │
│ Cost Multiplier: 1.24x          │
└─────────────────────────────────┘

WARNINGS
✅ No warnings - shipping is reasonable!
```

---

## ML Prediction Flow (Phase 2)

```text
CUSTOMER DATA
├─ Product: $99.99 electronics
├─ Distance: 559 km
├─ Weight: 0.5 kg
├─ Location: urban
├─ History: 5+ purchases
└─ Price sensitivity: 0.5 (medium)
        │
        ▼
ML_PREDICTOR.PY
├─ Feature Preparation (9 features)
│
├─ Heuristic Prediction (MVP phase)
│  ├─ Shipping fee estimate
│  ├─ Abandonment probability: 25%
│  ├─ Price sensitivity: 0.5
│  └─ Risk Level: LOW
│
└─ Generate Alternatives
   ├─ Economy: $7.26 (-$3.12 savings)
   ├─ Standard: $10.38 (Current)
   └─ Express: $15.57 (-$5.19 extra)
        │
        ▼
RECOMMENDATIONS to User
├─ "Save $3 with economy shipping!"
├─ "Buy $46 more for FREE shipping!"
└─ "Your cart is ready! 🎉"
```

---

## Data Flow

```text
USER
  │ Input (product, location)
  ▼
FRONTEND (React)
  │ HTTP POST/GET
  ▼
FLASK API SERVER
  │ Route to handler
  │ ┌──────────────────────┐
  │ │ shipping_calc.py     │
  │ │ fee_analyzer.py      │
  │ │ ml_predictor.py      │
  │ │ (Python modules)     │
  │ └──────────────────────┘
  │ Read from disk
  ▼
DATA FILES
├─ shipping_rates.csv
├─ cart_abandonment_sample.csv
└─ trained_models/ (Phase 2)
  │ JSON Response
  ▼
FRONTEND
  │ Display results
  ▼
USER SEES
├─ Cost breakdown
├─ Warnings
└─ Alternatives
```

---

## Warning System

```text
HIGH SHIPPING DETECTION

Input Analysis:
├─ Product Price: $50
├─ Shipping Fee: $20
└─ Ratio: 40% ⚠️

Evaluation:
├─ > 30% of product? YES → High severity
├─ Total fees > 40%? YES → Critical warning
└─ Cost multiplier > 1.5x? YES → Show warning

Output:
┌────────────────────────────────┐
│ ⚠️ HIGH RISK WARNING            │
├────────────────────────────────┤
│ 🔴 Shipping is 40% of product! ││
│ Your item costs $70 shipped     │
│ (50% MORE than product price)   │
│                                 │
│ 💡 SUGGESTIONS:                 │
│ • Try economy shipping: $14     │
│ • Buy $50 more for free ship    │
│ • Check other sellers           │
└────────────────────────────────┘
```

---

## Revenue Impact (Potential)

```text
Current State (Without Solution):
├─ Cart abandonment rate: 45%
├─ Avg cart value: $100
├─ Monthly transactions: 10,000
└─ Revenue lost to shipping: $450,000

With Transparency Solution:
├─ Cart abandonment rate: 28% (↓ 38%)
├─ Avg cart value: $105 (↑ 5%)
├─ Monthly transactions: 10,000
└─ Revenue gained: $350,000+ 📈

Key Success Factors:
✅ Show costs before checkout
✅ Provide cheaper alternatives
✅ Use risk-based recommendations
✅ Personalize based on behavior
```

---

## Technology Stack

```text
FRONTEND        BACKEND           DATA
┌───────────┐   ┌──────────────┐  ┌──────────┐
│ React 18  │   │ Python 3.8+  │  │ CSV      │
│ CSS3      │   │ Flask 2.3    │  │ Pandas   │
│ JavaScript│   │ NumPy        │  │ Jupyter  │
│ Fetch API │   │ Scikit-learn │  │ Seaborn  │
│           │   │ XGBoost      │  │ Matplot  │
└───────────┘   └──────────────┘  └──────────┘
      ↓               ↓                ↓
   User              Logic          Analysis
   Interface        Processing       Training
```

---

## Deployment Architecture

```text
DEVELOPMENT
├─ localhost:5000 (Backend API)
├─ localhost:3000 (Frontend React)
└─ Jupyter for ML notebooks

STAGING
├─ Docker container (Backend)
├─ CDN (Frontend static files)
└─ Test database (Sample data)

PRODUCTION (Phase 3)
├─ Kubernetes cluster (Backend)
├─ CloudFront (Frontend CDN)
├─ RDS (Real data)
├─ S3 (Models storage)
└─ CloudWatch (Monitoring)
```

---

## Success Metrics Dashboard (Phase 2)

```text
KEY METRICS
┌──────────────────────────────────┐
│ Cart Completion Rate:      ▓▓▓ 72% │
│ Shipping Cost Transparency: 95%    │
│ ML Prediction Accuracy:          │
│   ├─ Abandonment: 82%            │
│   ├─ Price sensitivity: 76%      │
│   └─ Risk level: 88%             │
│                                  │
│ Revenue Impact:                  │
│   ├─ Before: $550K/mo            │
│   └─ After: $900K/mo (+64%)      │
│                                  │
│ User Satisfaction:      ★★★★★ 4.7│
└──────────────────────────────────┘
```

---

*This architecture enables transparency, intelligence, and scale.*
