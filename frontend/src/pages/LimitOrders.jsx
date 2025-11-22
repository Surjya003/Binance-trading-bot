import React, { useState } from 'react';
import { ordersApi } from '../services/api';

const LimitOrders = () => {
    const [formData, setFormData] = useState({
        symbol: 'BTCUSDT',
        quantity: '',
        price: '',
        side: 'BUY'
    });
    const [status, setStatus] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            setStatus({ type: 'info', message: 'Placing order...' });
            const response = await ordersApi.placeLimitOrder(formData);
            setStatus({ type: 'success', message: `Order placed! ID: ${response.data.order.orderId}` });
        } catch (error) {
            setStatus({ type: 'error', message: error.response?.data?.detail || error.message });
        }
    };

    return (
        <div style={{ maxWidth: '600px', margin: '0 auto' }}>
            <h1 style={{ marginBottom: '2rem' }}>Limit Order</h1>
            <div className="glass-panel" style={{ padding: '2rem' }}>
                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    <div>
                        <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Symbol</label>
                        <input
                            className="input-field"
                            value={formData.symbol}
                            onChange={(e) => setFormData({ ...formData, symbol: e.target.value.toUpperCase() })}
                            placeholder="BTCUSDT"
                        />
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                        <div>
                            <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Quantity</label>
                            <input
                                className="input-field"
                                type="number"
                                step="any"
                                value={formData.quantity}
                                onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                                placeholder="0.001"
                            />
                        </div>
                        <div>
                            <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Price</label>
                            <input
                                className="input-field"
                                type="number"
                                step="any"
                                value={formData.price}
                                onChange={(e) => setFormData({ ...formData, price: e.target.value })}
                                placeholder="50000"
                            />
                        </div>
                    </div>
                    <div>
                        <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Side</label>
                        <select
                            className="input-field"
                            value={formData.side}
                            onChange={(e) => setFormData({ ...formData, side: e.target.value })}
                        >
                            <option value="BUY">BUY</option>
                            <option value="SELL">SELL</option>
                        </select>
                    </div>
                    <button type="submit" className="btn btn-primary" style={{ marginTop: '1rem' }}>
                        Place Limit Order
                    </button>
                </form>

                {status && (
                    <div style={{
                        marginTop: '1.5rem',
                        padding: '1rem',
                        borderRadius: '6px',
                        backgroundColor: status.type === 'error' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.2)',
                        color: status.type === 'error' ? '#fca5a5' : '#6ee7b7'
                    }}>
                        {status.message}
                    </div>
                )}
            </div>
        </div>
    );
};

export default LimitOrders;
