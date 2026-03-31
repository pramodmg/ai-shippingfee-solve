# 🚀 Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 14+ (for frontend, optional)

## Running the Backend

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or, if you prefer to install just the essentials:

```bash
pip install Flask Flask-CORS numpy pandas scikit-learn
```

### 2. Start the API Server

```bash
python3 src/backend/api/app.py
```

You should see:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### 3. Test the API

In another terminal:

```bash
# Health check
curl http://localhost:5000/api/health

# Expected response:
# {"status":"healthy","service":"Shipping Fee Calculator"}
```

### 4. Try a Sample Calculation

```bash
curl -X POST http://localhost:5000/api/calculator/estimate \
  -H "Content-Type: application/json" \
  -d '{
    "product_price": 99.99,
    "shipping_fee": 15.00
  }' | jq .
```

## Running the Frontend (Optional)

### 1. Install Node Dependencies

```bash
npm install
```

### 2. Start React App

```bash
npm start
```

The calculator will open at `http://localhost:3000`

## Testing the Backend

### Run Unit Tests

```bash
python3 -m pytest tests/test_backend.py -v
```

### Run Verification Script

```bash
python3 verify.py
```

## Using the Shipping Calculator API

### Example 1: Simple Estimate

```bash
curl "http://localhost:5000/api/calculator/estimate?product_price=50&shipping_fee=10"
```

### Example 2: Full Estimate with Distance

```bash
curl -X POST http://localhost:5000/api/calculator/full-estimate \
  -H "Content-Type: application/json" \
  -d '{
    "product_price": 99.99,
    "product_category": "electronics",
    "origin": [37.7749, -122.4194],
    "destination": [34.0522, -118.2437],
    "apply_tax": true
  }'
```

### Example 3: Compare Shipping Alternatives

```bash
curl -X POST http://localhost:5000/api/calculator/compare-alternatives \
  -H "Content-Type: application/json" \
  -d '{
    "product_price": 99.99,
    "current_shipping": 15.00,
    "alternatives": [10.00, 20.00, 25.00]
  }'
```

## File Structure

```
ai-shippingfee-solve/
├── src/backend/
│   ├── shipping_calc.py       ← Core calculator
│   ├── fee_analyzer.py         ← Fee breakdown
│   ├── ml_predictor.py         ← ML predictions
│   └── api/
│       └── app.py              ← Flask server
│
├── src/frontend/
│   ├── ShippingCalculator.jsx  ← React component
│   └── ShippingCalculator.css  ← Styling
│
├── data/
│   ├── shipping_rates.csv      ← Rate tables
│   └── cart_abandonment_sample.csv ← Sample data
│
├── ml_training/
│   └── shipping_ml_analysis.ipynb ← ML notebook
│
├── tests/
│   └── test_backend.py         ← Unit tests
│
└── requirements.txt            ← Dependencies
```

## Core Features

### 🚚 Shipping Calculator

- Distance-based rates
- Zone-based pricing
- Category-based weight estimation

### 💰 Fee Analyzer

- Itemized cost breakdown
- Platform fees & tax
- Cost-to-value analysis
- Automatic warnings

### 🤖 ML Predictor

- Abandonment probability
- Price sensitivity scoring
- Risk level determination
- Alternative suggestions

### 📡 REST API

7 production endpoints for all operations

### 🎨 React Component

Interactive UI with real-time calculations

## Troubleshooting

### Port Already in Use

```bash
# Use different port
python3 src/backend/api/app.py -p 5001
```

### Module Not Found

```bash
# Verify Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src/backend"
python3 verify.py
```

### Import Errors

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

## Documentation

- **README.md** - Complete documentation
- **ARCHITECTURE.md** - Technical design
- **PROJECT_SUMMARY.md** - What was built
- **docs/** - Additional specifications

## Next Steps

1. ✅ Start the backend server (`python3 src/backend/api/app.py`)
2. ✅ Test the API endpoints (use examples above)
3. ✅ Run the React calculator (optional, `npm start`)
4. 🔄 Phase 2: Train ML models with real data
5. 🔄 Phase 3: Deploy to production

## Support

For issues or questions:

1. Check the logs in the terminal
2. Review error messages with `-v` verbose flag
3. Check `PROJECT_SUMMARY.md` for overview
4. Review source code with clear comments

Happy shipping! 🚀
