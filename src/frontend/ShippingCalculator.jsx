import React, { useState, useEffect } from 'react';
import './ShippingCalculator.css';

const ShippingCalculator = () => {
    const [formData, setFormData] = useState({
        productPrice: 50.0,
        productCategory: 'electronics',
        itemCount: 1,
        originZip: '94102', // San Francisco
        destinationZip: '90210', // Los Angeles
        applyTax: true
    });

    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const productCategories = [
        'electronics',
        'clothing',
        'books',
        'furniture',
        'toys',
        'sports'
    ];

    const handleInputChange = (e) => {
        const { name, value, type, checked } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: type === 'checkbox' ? checked : value
        }));
    };

    const calculateShipping = async () => {
        setLoading(true);
        setError(null);

        try {
            const response = await fetch('http://localhost:5000/api/calculator/full-estimate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    product_price: parseFloat(formData.productPrice),
                    product_category: formData.productCategory,
                    item_count: parseInt(formData.itemCount),
                    origin: [37.7749, -122.4194], // SF coordinates (would be dynamic)
                    destination: [34.0522, -118.2437], // LA coordinates (would be dynamic)
                    apply_tax: formData.applyTax
                })
            });

            if (!response.ok) {
                throw new Error('Failed to calculate shipping');
            }

            const data = await response.json();
            if (data.success) {
                setResult(data);
            } else {
                setError(data.error || 'Calculation failed');
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="shipping-calculator">
            <div className="calculator-container">
                <h1>🚚 Shipping Fee Calculator</h1>
                <p className="subtitle">Know the true cost before checkout</p>

                {/* Input Form */}
                <div className="input-section">
                    <div className="form-group">
                        <label htmlFor="productPrice">Product Price ($)</label>
                        <input
                            type="number"
                            id="productPrice"
                            name="productPrice"
                            value={formData.productPrice}
                            onChange={handleInputChange}
                            min="0"
                            step="0.01"
                            placeholder="0.00"
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="productCategory">Product Category</label>
                        <select
                            id="productCategory"
                            name="productCategory"
                            value={formData.productCategory}
                            onChange={handleInputChange}
                        >
                            {productCategories.map(cat => (
                                <option key={cat} value={cat}>
                                    {cat.charAt(0).toUpperCase() + cat.slice(1)}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="form-group">
                        <label htmlFor="itemCount">Number of Items</label>
                        <input
                            type="number"
                            id="itemCount"
                            name="itemCount"
                            value={formData.itemCount}
                            onChange={handleInputChange}
                            min="1"
                            step="1"
                        />
                    </div>

                    <div className="form-group checkbox">
                        <input
                            type="checkbox"
                            id="applyTax"
                            name="applyTax"
                            checked={formData.applyTax}
                            onChange={handleInputChange}
                        />
                        <label htmlFor="applyTax">Include tax in calculation</label>
                    </div>

                    <button
                        className="calculate-btn"
                        onClick={calculateShipping}
                        disabled={loading}
                    >
                        {loading ? 'Calculating...' : 'Calculate Shipping'}
                    </button>
                </div>

                {/* Error Display */}
                {error && (
                    <div className="error-message">
                        ⚠️ {error}
                    </div>
                )}

                {/* Results */}
                {result && (
                    <div className="results-section">
                        <h2>Cost Breakdown</h2>

                        {/* Cost Summary */}
                        <div className="cost-summary">
                            <div className="summary-item">
                                <span className="label">Product Price:</span>
                                <span className="value">${result.breakdown.product_price.toFixed(2)}</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Shipping Fee:</span>
                                <span className="value">${result.breakdown.shipping_fee.toFixed(2)}</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Handling Charge:</span>
                                <span className="value">${result.breakdown.handling_charge.toFixed(2)}</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Platform Fee:</span>
                                <span className="value">${result.breakdown.platform_fee.toFixed(2)}</span>
                            </div>
                            <div className="summary-item">
                                <span className="label">Tax:</span>
                                <span className="value">${result.breakdown.tax.toFixed(2)}</span>
                            </div>
                            <div className="summary-item total">
                                <span className="label">Total Cost:</span>
                                <span className="value">${result.breakdown.total_cost.toFixed(2)}</span>
                            </div>
                        </div>

                        {/* Impact Analysis */}
                        <div className="impact-analysis">
                            <h3>Fee Impact Analysis</h3>
                            <div className="impact-metrics">
                                <div className="metric">
                                    <span className="metric-label">Total Fees:</span>
                                    <span className="metric-value">
                                        ${result.impact_analysis.total_fees.toFixed(2)}
                                        <span className="metric-percentage">
                                            {result.impact_analysis.fee_percentage_of_total}% of total
                                        </span>
                                    </span>
                                </div>
                                <div className="metric">
                                    <span className="metric-label">Shipping / Product:</span>
                                    <span className="metric-value">
                                        {result.impact_analysis.shipping_percentage_of_product}%
                                    </span>
                                </div>
                                <div className="metric">
                                    <span className="metric-label">Cost Multiplier:</span>
                                    <span className="metric-value">
                                        {result.impact_analysis.cost_multiplier}x
                                    </span>
                                </div>
                            </div>
                        </div>

                        {/* Warnings */}
                        {result.impact_analysis.warnings && result.impact_analysis.warnings.length > 0 && (
                            <div className="warnings-section">
                                <h3>⚠️ Warnings</h3>
                                {result.impact_analysis.warnings.map((warning, idx) => (
                                    <div
                                        key={idx}
                                        className={`warning warning-${warning.severity}`}
                                    >
                                        <span className="warning-type">{warning.type}:</span>
                                        <span className="warning-message">{warning.message}</span>
                                    </div>
                                ))}
                            </div>
                        )}

                        {/* Additional Info */}
                        <div className="additional-info">
                            <p>
                                <strong>Distance:</strong> {result.distance_km.toFixed(0)} km
                            </p>
                            <p>
                                <strong>Shipping Zone:</strong> {result.zone}
                            </p>
                            <p>
                                <strong>Delivery Time:</strong> Approximately 5-7 business days
                            </p>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default ShippingCalculator;
