"""
Simple Shipping Fee Calculator Backend
Solves: Hidden shipping fees that inflate checkout cost by 30-50%
"""

from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import math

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

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "✅ Server is running!", "version": "Phase 1 Simple"})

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
        
        return jsonify(costs)
    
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
    print("\n" + "="*60)
    print("🚀 SHIPPING CALCULATOR - Phase 1 Simple Edition")
    print("="*60)
    print("\n📍 Server running at: http://127.0.0.1:9000")
    print("\n🌐 Open your browser: http://127.0.0.1:9000")
    print("\n📊 API Test: curl http://127.0.0.1:9000/api/health")
    print("\n" + "="*60 + "\n")
    
    app.run(debug=False, host='0.0.0.0', port=9000)
