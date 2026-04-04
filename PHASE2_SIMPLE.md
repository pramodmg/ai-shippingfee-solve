# Phase 2 - Simple Edition

Goal: predict checkout abandonment risk and suggest interventions, while keeping setup as simple as Phase 1.

## 1) Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install flask flask-cors
```

## 2) Run

```bash
python3 simple_backend.py
```

If port `9000` is busy, run on a different port:

```bash
PORT=9010 python3 simple_backend.py
```

Server URL:

- App: <http://127.0.0.1>:<PORT>
- Health: <http://127.0.0.1>:<PORT>/api/health

## 3) What is new in Phase 2

- Abandonment risk scoring (low, medium, high, critical)
- Estimated abandonment probability (%)
- Recommended actions to reduce drop-off
- New endpoint: `/api/predict`

## 4) Quick API tests

### A) Full calculation + Phase 2 prediction

```bash
curl -X POST http://127.0.0.1:<PORT>/api/calculate \
  -H "Content-Type: application/json" \
  -d '{"zip_code":"10001","product_price":29.99}'
```

### B) Phase 2 risk endpoint

```bash
curl -X POST http://127.0.0.1:<PORT>/api/predict \
  -H "Content-Type: application/json" \
  -d '{"zip_code":"90210","product_price":19.99}'
```

### C) Compare shipping options

```bash
curl -X POST http://127.0.0.1:<PORT>/api/compare \
  -H "Content-Type: application/json" \
  -d '{"zip_code":"60601","product_price":49.99}'
```

## 5) Response fields to watch

From `/api/predict`:

- `prediction.abandonment_percent`
- `prediction.risk_level`
- `prediction.top_drivers`
- `prediction.recommendations`

From `/api/calculate`:

- `fee_percentage`
- `warning`
- `phase2_prediction` (nested prediction object)

## 6) Risk interpretation

- `low`: no immediate intervention needed
- `medium`: show fee transparency and economy option
- `high`: add discount/coupon prompt
- `critical`: trigger strongest retention flow

## 7) Current model type

This is a lightweight heuristic model (`heuristic-v1`) designed for speed and no extra dependencies.

When ready, you can replace it with a trained model (for example XGBoost) behind the same `/api/predict` contract.
