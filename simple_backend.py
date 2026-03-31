"""
Simple Shipping Fee Calculator Backend
Solves: Hidden shipping fees that inflate checkout cost by 30-50%
"""

from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import math
import os

app = Flask(__name__)
CORS(app)

ZIP_COORDINATES = {
    "10001": (40.7128, -74.0060), "90210": (34.0900, -118.4065),
    "60601": (41.8781, -87.6298), "77001": (29.7604, -95.3698),
    "76101": (32.7767, -97.3331), "85001": (33.4484, -112.0742),
    "19101": (39.9526, -75.1652), "78201": (29.4241, -98.4936),
    "92101": (32.7157, -117.1611), "75201": (32.7767, -96.7970),
}

PLATFORM_FEE_PERCENT = 10
TAX_RATE = 0.08875
HANDLING_FEE = 2.00


def clamp(value, low, high):
    return max(low, min(value, high))

def get_distance_from_zip(zip_code):
    if zip_code in ZIP_COORDINATES:
        lat, lon = ZIP_COORDINATES[zip_code]
        distance = math.sqrt((lat - 40.7128) ** 2 + (lon + 74.0060) ** 2) * 111
        return min(distance, 4500)
    else:
        return (hash(zip_code) % 4000) + 100

def get_shipping_cost(distance):
    if distance < 500:
        return 5.00, "Local"
    elif distance < 1000:
        return 8.50, "Regional"
    elif distance < 2000:
        return 12.00, "National"
    else:
        return 15.00, "Long Distance"

def calculate_costs(product_price, shipping_cost):
    platform_fee = product_price * (PLATFORM_FEE_PERCENT / 100)
    subtotal = product_price + shipping_cost + platform_fee + HANDLING_FEE
    tax = subtotal * TAX_RATE
    total = subtotal + tax
    
    return {
        "product_price": round(product_price, 2),
        "shipping_cost": round(shipping_cost, 2),
        "platform_fee": round(platform_fee, 2),
        "handling_fee": round(HANDLING_FEE, 2),
        "subtotal": round(subtotal, 2),
        "tax": round(tax, 2),
        "total_cost": round(total, 2),
        "fee_percentage": round(((shipping_cost + platform_fee + HANDLING_FEE) / product_price) * 100),
    }

def get_warning(fee_percentage):
    if fee_percentage > 50:
        return "🚨 CRITICAL: Fees are over 50% of product price!"
    elif fee_percentage > 40:
        return "⚠️  HIGH: Fees exceed 40% of product price"
    elif fee_percentage > 30:
        return "⚡ CAUTION: Fees are 30-40% of product price"
    else:
        return "✅ Acceptable fee level"


def get_risk_level(probability):
    if probability >= 0.65:
        return "critical"
    if probability >= 0.45:
        return "high"
    if probability >= 0.25:
        return "medium"
    return "low"


def build_recommendations(costs, risk_level, probability):
    recommendations = []

    if costs["shipping_cost"] >= 10:
        recommendations.append("Offer economy shipping at 20-30% lower shipping price")

    if costs["fee_percentage"] >= 40:
        recommendations.append("Show a fee transparency badge on product page before checkout")

    if costs["total_cost"] >= 50:
        gap = round(max(0, 75 - costs["product_price"]), 2)
        recommendations.append(
            f"Show free-shipping threshold prompt: add ${gap} more to unlock free shipping"
        )

    if risk_level in ("high", "critical"):
        recommendations.append("Trigger coupon popup (5-10%) to prevent checkout abandonment")

    if probability < 0.25:
        recommendations.append("No urgent intervention needed; continue with normal checkout flow")

    return recommendations


def predict_abandonment_risk(costs, distance_km, zone, product_price):
    """
    Phase 2 lightweight model: heuristic score that approximates checkout abandonment risk
    without requiring heavy ML dependencies.
    """
    fee_ratio = costs["fee_percentage"] / 100.0
    shipping_ratio = costs["shipping_cost"] / max(product_price, 0.01)
    distance_factor = min(distance_km / 3000.0, 1.0) * 0.15

    # Budget orders are more sensitive to fees.
    price_sensitivity_factor = 0.10 if product_price < 25 else (0.05 if product_price < 50 else 0.0)

    score = (
        0.08
        + (fee_ratio * 0.55)
        + (shipping_ratio * 0.20)
        + distance_factor
        + price_sensitivity_factor
    )

    if zone == "Long Distance":
        score += 0.05

    probability = round(clamp(score, 0.01, 0.95), 2)
    risk_level = get_risk_level(probability)

    return {
        "model": "heuristic-v1",
        "abandonment_probability": probability,
        "abandonment_percent": round(probability * 100, 1),
        "risk_level": risk_level,
        "top_drivers": [
            f"fee_percentage={costs['fee_percentage']}%",
            f"shipping_to_price_ratio={round(shipping_ratio, 2)}",
            f"distance_km={round(distance_km, 1)}",
        ],
        "recommendations": build_recommendations(costs, risk_level, probability),
    }

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "✅ Server is running!", "version": "Phase 2 Simple"})

@app.route("/api/calculate", methods=["POST"])
def calculate():
    try:
        data = request.json
        zip_code = str(data.get("zip_code", "10001"))
        product_price = float(data.get("product_price", 29.99))
        
        if product_price <= 0:
            return jsonify({"error": "Product price must be positive"}), 400
        
        distance = get_distance_from_zip(zip_code)
        shipping_cost, zone = get_shipping_cost(distance)
        
        costs = calculate_costs(product_price, shipping_cost)
        costs["zone"] = zone
        costs["distance_km"] = round(distance, 1)
        costs["zip_code"] = zip_code
        costs["warning"] = get_warning(costs["fee_percentage"])
        costs["phase2_prediction"] = predict_abandonment_risk(costs, distance, zone, product_price)
        
        return jsonify(costs)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        zip_code = str(data.get("zip_code", "10001"))
        product_price = float(data.get("product_price", 29.99))

        if product_price <= 0:
            return jsonify({"error": "Product price must be positive"}), 400

        distance = get_distance_from_zip(zip_code)
        shipping_cost, zone = get_shipping_cost(distance)
        costs = calculate_costs(product_price, shipping_cost)

        prediction = predict_abandonment_risk(costs, distance, zone, product_price)

        return jsonify(
            {
                "zip_code": zip_code,
                "zone": zone,
                "distance_km": round(distance, 1),
                "cost_breakdown": costs,
                "prediction": prediction,
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/compare", methods=["POST"])
def compare():
    try:
        data = request.json
        zip_code = str(data.get("zip_code", "10001"))
        product_price = float(data.get("product_price", 29.99))
        
        distance = get_distance_from_zip(zip_code)
        standard_cost, standard_zone = get_shipping_cost(distance)
        
        standard_total = calculate_costs(product_price, standard_cost)
        expedited_cost = standard_cost * 2
        expedited_total = calculate_costs(product_price, expedited_cost)
        
        economy_cost = standard_cost * 0.7
        economy_total = calculate_costs(product_price, economy_cost)
        
        return jsonify({
            "standard": {**standard_total, "days": "5-7", "type": "Standard"},
            "expedited": {**expedited_total, "days": "2-3", "type": "Expedited"},
            "economy": {**economy_total, "days": "10-14", "type": "Economy"},
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shipping Fee Calculator</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            max-width: 500px;
            width: 100%;
            padding: 40px;
        }
        h1 { color: #333; margin-bottom: 10px; font-size: 28px; }
        .subtitle { color: #666; margin-bottom: 30px; font-size: 14px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; color: #333; font-weight: 600; margin-bottom: 8px; font-size: 14px; }
        input, select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 14px;
        }
        input:focus, select:focus { outline: none; border-color: #667eea; }
        button {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
        }
        button:hover { transform: translateY(-2px); box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4); }
        .result {
            background: #f5f5f5;
            border-radius: 8px;
            padding: 24px;
            margin-top: 30px;
            display: none;
        }
        .result.show { display: block; }
        .result-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #e0e0e0;
            font-size: 14px;
        }
        .result-item:last-child { border-bottom: none; }
        .label { color: #666; font-weight: 500; }
        .value { color: #333; font-weight: 600; }
        .total-line {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px;
            border-radius: 6px;
            margin-top: 15px;
            display: flex;
            justify-content: space-between;
            font-size: 18px;
            font-weight: 700;
        }
        .warning {
            padding: 12px;
            border-radius: 6px;
            margin-top: 15px;
            font-size: 13px;
            font-weight: 600;
        }
        .warning.critical { background: #ffe6e6; color: #d32f2f; border-left: 4px solid #d32f2f; }
        .warning.high { background: #fff3e0; color: #f57c00; border-left: 4px solid #f57c00; }
        .warning.caution { background: #fff9e6; color: #fbc02d; border-left: 4px solid #fbc02d; }
        .warning.success { background: #e8f5e9; color: #388e3c; border-left: 4px solid #388e3c; }
        .phase2 {
            margin-top: 18px;
            padding: 14px;
            border-radius: 8px;
            background: #f8f9ff;
            border: 1px solid #dfe3ff;
        }
        .phase2 h3 {
            color: #2f3a8f;
            font-size: 14px;
            margin-bottom: 10px;
        }
        .phase2-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
            font-size: 13px;
        }
        .risk-badge {
            display: inline-block;
            border-radius: 999px;
            padding: 4px 10px;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }
        .risk-low { background: #e8f5e9; color: #2e7d32; }
        .risk-medium { background: #fff8e1; color: #b28704; }
        .risk-high { background: #fff3e0; color: #ef6c00; }
        .risk-critical { background: #ffebee; color: #c62828; }
        .phase2-list-title {
            margin-top: 10px;
            margin-bottom: 5px;
            color: #495057;
            font-size: 12px;
            font-weight: 700;
        }
        .phase2-list {
            margin-left: 18px;
            color: #4a4a4a;
            font-size: 12px;
            line-height: 1.4;
        }
        .loading { display: none; text-align: center; color: #667eea; font-weight: 600; margin-top: 10px; }
        .error { background: #ffe6e6; color: #d32f2f; padding: 12px; border-radius: 6px; margin-top: 15px; display: none; font-size: 13px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>💳 Shipping Calculator</h1>
        <p class="subtitle">See your real total cost before checkout</p>
        
        <form id="calculatorForm">
            <div class="form-group">
                <label for="zipCode">ZIP Code</label>
                <input type="text" id="zipCode" placeholder="e.g., 10001" value="10001" required>
            </div>
            
            <div class="form-group">
                <label for="productPrice">Product Price ($)</label>
                <input type="number" id="productPrice" placeholder="e.g., 29.99" value="29.99" step="0.01" min="0" required>
            </div>
            
            <div class="form-group">
                <label for="category">Category</label>
                <select id="category">
                    <option>Electronics</option>
                    <option>Clothing</option>
                    <option>Books</option>
                </select>
            </div>
            
            <button type="submit">Calculate Total Cost</button>
        </form>
        
        <div class="loading" id="loading">⏳ Calculating...</div>
        <div class="error" id="error"></div>
        
        <div class="result" id="result">
            <div class="result-item">
                <span class="label">Product</span>
                <span class="value">$<span id="productPriceResult">0.00</span></span>
            </div>
            <div class="result-item">
                <span class="label">Shipping</span>
                <span class="value">$<span id="shippingResult">0.00</span></span>
            </div>
            <div class="result-item">
                <span class="label">Platform Fee</span>
                <span class="value">$<span id="platformFeeResult">0.00</span></span>
            </div>
            <div class="result-item">
                <span class="label">Tax</span>
                <span class="value">$<span id="taxResult">0.00</span></span>
            </div>
            <div class="total-line">
                <span>TOTAL</span>
                <span>$<span id="totalResult">0.00</span></span>
            </div>
            <div class="warning" id="warning"></div>

            <div class="phase2" id="phase2Panel">
                <h3>Phase 2: Checkout Abandonment Risk</h3>
                <div class="phase2-row">
                    <span>Risk Level</span>
                    <span id="riskLevelBadge" class="risk-badge risk-low">LOW</span>
                </div>
                <div class="phase2-row">
                    <span>Abandonment Probability</span>
                    <span><strong id="abandonmentPercent">0.0%</strong></span>
                </div>

                <div class="phase2-list-title">Top Drivers</div>
                <ul class="phase2-list" id="topDrivers"></ul>

                <div class="phase2-list-title">Recommended Actions</div>
                <ul class="phase2-list" id="recommendations"></ul>
            </div>
        </div>
    </div>
    
    <script>
        document.getElementById("calculatorForm").addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const zipCode = document.getElementById("zipCode").value;
            const productPrice = parseFloat(document.getElementById("productPrice").value);
            const category = document.getElementById("category").value;
            
            const loading = document.getElementById("loading");
            const error = document.getElementById("error");
            const result = document.getElementById("result");
            
            loading.style.display = "block";
            error.style.display = "none";
            result.classList.remove("show");
            
            try {
                const response = await fetch("/api/calculate", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({zip_code: zipCode, product_price: productPrice, category})
                });
                
                if (!response.ok) throw new Error("API Error");
                
                const data = await response.json();
                const prediction = data.phase2_prediction || null;
                
                document.getElementById("productPriceResult").textContent = data.product_price.toFixed(2);
                document.getElementById("shippingResult").textContent = data.shipping_cost.toFixed(2);
                document.getElementById("platformFeeResult").textContent = data.platform_fee.toFixed(2);
                document.getElementById("taxResult").textContent = data.tax.toFixed(2);
                document.getElementById("totalResult").textContent = data.total_cost.toFixed(2);
                
                const warningEl = document.getElementById("warning");
                warningEl.textContent = data.warning;
                if (data.fee_percentage > 50) warningEl.className = "warning critical";
                else if (data.fee_percentage > 40) warningEl.className = "warning high";
                else if (data.fee_percentage > 30) warningEl.className = "warning caution";
                else warningEl.className = "warning success";

                if (prediction) {
                    const riskLevel = String(prediction.risk_level || "low").toLowerCase();
                    const riskBadge = document.getElementById("riskLevelBadge");
                    riskBadge.textContent = riskLevel.toUpperCase();
                    riskBadge.className = `risk-badge risk-${riskLevel}`;

                    document.getElementById("abandonmentPercent").textContent = `${(prediction.abandonment_percent || 0).toFixed(1)}%`;

                    const driversEl = document.getElementById("topDrivers");
                    driversEl.innerHTML = "";
                    (prediction.top_drivers || []).forEach((driver) => {
                        const li = document.createElement("li");
                        li.textContent = driver;
                        driversEl.appendChild(li);
                    });

                    const recsEl = document.getElementById("recommendations");
                    recsEl.innerHTML = "";
                    (prediction.recommendations || []).forEach((rec) => {
                        const li = document.createElement("li");
                        li.textContent = rec;
                        recsEl.appendChild(li);
                    });
                }
                
                result.classList.add("show");
            } catch (err) {
                error.style.display = "block";
                error.textContent = "Error: " + err.message;
            } finally {
                loading.style.display = "none";
            }
        });
        
        document.getElementById("calculatorForm").dispatchEvent(new Event("submit"));
    </script>
</body>
</html>
"""

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "9000"))
    base_url = f"http://127.0.0.1:{port}"

    print("\n" + "="*60)
    print("🚀 SHIPPING CALCULATOR - Phase 2 Simple Edition")
    print("="*60)
    print(f"\n📍 Server running at: {base_url}")
    print(f"\n🌐 Open your browser: {base_url}")
    print(f"\n📊 API Test: curl {base_url}/api/health")
    print("\n" + "="*60 + "\n")

    app.run(debug=False, host='0.0.0.0', port=port)
