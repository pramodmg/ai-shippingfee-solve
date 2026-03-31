# Phase 1 - Simple Edition ✨

**Goal:** Solve shipping fee transparency with minimal setup.

---

## 📋 What We're Building

A **Shipping Cost Calculator** that shows:

- ✅ Estimated shipping cost before checkout
- ✅ Complete cost breakdown (product + shipping + fees)
- ✅ Warning when fees are too high
- ✅ Alternative shipping options

---

## 🚀 Installation (3 Steps)

### Step 1: Install Python Dependencies

```bash
pip install flask flask-cors
```

**That's it!** No complex setup needed.

---

### Step 2: Start the Backend Server

```bash
python3 simple_backend.py
```

You should see:

```
✅ Server running on http://127.0.0.1:5000
```

---

### Step 3: Open the Calculator

Open your browser:

```
http://127.0.0.1:5000
```

Done! ✨

---

## 🎯 How to Use

### **Simple Calculator**

1. Enter your **ZIP code** (e.g., "10001" for NYC)
2. Enter **product price** (e.g., "$29.99")
3. Select **product category** (Electronics, Clothing, Books)
4. Click **Calculate**

### **You'll See:**

```
Product Cost:      $29.99
Shipping Cost:     $8.50
Platform Fee:      $3.00
Tax (8.875%):      $2.69
━━━━━━━━━━━━━━━━━━━━━━━
TOTAL COST:        $44.18

⚠️  WARNING: Fees are 47% of product price!
```

---

## 🧪 Test the API (Optional)

### **Health Check**

```bash
curl http://127.0.0.1:5000/api/health
```

### **Calculate Shipping**

```bash
curl -X POST http://127.0.0.1:5000/api/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "zip_code": "10001",
    "product_price": 29.99,
    "category": "Electronics"
  }'
```

### **Response:**

```json
{
  "product_price": 29.99,
  "shipping_cost": 8.50,
  "platform_fee": 3.00,
  "tax": 2.69,
  "total_cost": 44.18,
  "fee_percentage": 47,
  "warning": "High fees - consider free shipping options"
}
```

---

## 📂 Files Used

- **Backend:** `simple_backend.py` (single file, ~150 lines)
- **Frontend:** `simple_index.html` (embedded in backend)

---

## 🎨 Features

| Feature | Status |
|---------|--------|
| Real-time cost calculation | ✅ |
| Cost breakdown | ✅ |
| Fee warnings | ✅ |
| Mobile responsive | ✅ |
| Dark mode friendly | ✅ |
| No build tools needed | ✅ |

---

## 📊 Problem Solved

**Before:** Customers see $29.99 product, shocked by $44.18 total  
**After:** They see all costs upfront on our calculator

**Result:** Informed decisions, reduced cart abandonment 🎯
