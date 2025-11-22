import React, { useState, useEffect } from 'react';
import { ocoApi } from '../services/api';
import Modal from '../components/Modal';
import Notification from '../components/Notification';
import LoadingSpinner from '../components/LoadingSpinner';

const OCO = () => {
    const [formData, setFormData] = useState({
        symbol: 'BTCUSDT',
        quantity: '',
        limitPrice: '', // Take Profit
        stopPrice: '', // Stop Trigger
        stopLimitPrice: '', // Stop Limit
        side: 'BUY'
    });
    const [showConfirmModal, setShowConfirmModal] = useState(false);
    const [notification, setNotification] = useState(null);
    const [loading, setLoading] = useState(false);
    const [activeOrders, setActiveOrders] = useState([]);
    const [loadingOrders, setLoadingOrders] = useState(true);

    useEffect(() => {
        fetchActiveOrders();
    }, []);

    const fetchActiveOrders = async () => {
        try {
            const response = await ocoApi.getActiveOrders();
            setActiveOrders(response.data.data.orders || []);
        } catch (error) {
            console.error('Error fetching active orders:', error);
        } finally {
            setLoadingOrders(false);
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        // Basic validation
        if (!formData.quantity || parseFloat(formData.quantity) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid quantity' });
            return;
        }
        if (!formData.limitPrice || parseFloat(formData.limitPrice) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid take profit price' });
            return;
        }
        if (!formData.stopPrice || parseFloat(formData.stopPrice) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid stop price' });
            return;
        }
        if (!formData.stopLimitPrice || parseFloat(formData.stopLimitPrice) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid stop limit price' });
            return;
        }

        // Logic validation
        const limit = parseFloat(formData.limitPrice);
        const stop = parseFloat(formData.stopPrice);

        if (formData.side === 'BUY') {
            // For BUY: Limit < Current < Stop (usually) or Limit < Stop
            // Actually for OCO Buy:
            // Limit Maker (Take Profit) should be LOWER than current price (buying the dip)
            // Stop Loss should be HIGHER than current price (buying the breakout)
            // But OCO is flexible. Standard OCO:
            // Price A (Limit Maker)
            // Price B (Stop Trigger) -> Price C (Stop Limit)

            if (limit > stop) {
                setNotification({
                    type: 'warning',
                    message: 'For BUY orders, Take Profit (Limit) is usually lower than Stop Price. Are you sure?'
                });
            }
        } else {
            // For SELL: Limit > Current > Stop
            // Limit Maker (Take Profit) should be HIGHER than current price
            // Stop Loss should be LOWER than current price
            if (limit < stop) {
                setNotification({
                    type: 'warning',
                    message: 'For SELL orders, Take Profit (Limit) is usually higher than Stop Price. Are you sure?'
                });
            }
        }

        setShowConfirmModal(true);
    };

    const confirmOrder = async () => {
        setLoading(true);
        setShowConfirmModal(false);
        try {
            const payload = {
                symbol: formData.symbol,
                side: formData.side,
                quantity: parseFloat(formData.quantity),
                limit_price: parseFloat(formData.limitPrice),
                stop_price: parseFloat(formData.stopPrice),
                stop_limit_price: parseFloat(formData.stopLimitPrice)
            };

            const response = await ocoApi.placeOrder(payload);
            setNotification({
                type: 'success',
                message: `OCO order placed successfully! List ID: ${response.data.data.orderListId}`
            });
            setFormData({ ...formData, quantity: '', limitPrice: '', stopPrice: '', stopLimitPrice: '' });
            fetchActiveOrders();
        } catch (error) {
            setNotification({
                type: 'error',
                message: error.response?.data?.detail || error.message
            });
        } finally {
            setLoading(false);
        }
    };

    const handleCancelOrder = async (orderListId) => {
        if (!window.confirm('Are you sure you want to cancel this OCO order?')) return;

        try {
            await ocoApi.cancelOrder(orderListId);
            setNotification({ type: 'success', message: 'OCO order cancelled successfully' });
            fetchActiveOrders();
        } catch (error) {
            setNotification({
                type: 'error',
                message: error.response?.data?.detail || error.message
            });
        }
    };

    return (
        <div>
            <h1 style={{ marginBottom: '2rem', fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                🔀 OCO Orders
            </h1>

            {notification && (
                <Notification
                    message={notification.message}
                    type={notification.type}
                    onClose={() => setNotification(null)}
                />
            )}

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.5fr', gap: '2rem' }}>
                {/* Order Form */}
                <div className="glass-panel" style={{ padding: '2rem', height: 'fit-content' }}>
                    <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                        Place OCO Order
                    </h2>
                    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                        <div className="form-group">
                            <label className="label">Trading Pair</label>
                            <input
                                className="input-field"
                                value={formData.symbol}
                                onChange={(e) => setFormData({ ...formData, symbol: e.target.value.toUpperCase() })}
                                placeholder="BTCUSDT"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label className="label">Side</label>
                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                                <button
                                    type="button"
                                    className={formData.side === 'BUY' ? 'btn btn-success' : 'btn btn-outline'}
                                    onClick={() => setFormData({ ...formData, side: 'BUY' })}
                                    style={{ width: '100%' }}
                                >
                                    🟢 BUY
                                </button>
                                <button
                                    type="button"
                                    className={formData.side === 'SELL' ? 'btn btn-danger' : 'btn btn-outline'}
                                    onClick={() => setFormData({ ...formData, side: 'SELL' })}
                                    style={{ width: '100%' }}
                                >
                                    🔴 SELL
                                </button>
                            </div>
                        </div>

                        <div className="form-group">
                            <label className="label">Take Profit (Limit)</label>
                            <input
                                className="input-field"
                                type="number"
                                step="any"
                                value={formData.limitPrice}
                                onChange={(e) => setFormData({ ...formData, limitPrice: e.target.value })}
                                placeholder="Price to take profit"
                                required
                            />
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                            <div className="form-group">
                                <label className="label">Stop Trigger</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    step="any"
                                    value={formData.stopPrice}
                                    onChange={(e) => setFormData({ ...formData, stopPrice: e.target.value })}
                                    placeholder="Trigger Price"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label className="label">Stop Limit</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    step="any"
                                    value={formData.stopLimitPrice}
                                    onChange={(e) => setFormData({ ...formData, stopLimitPrice: e.target.value })}
                                    placeholder="Execution Price"
                                    required
                                />
                            </div>
                        </div>

                        <div className="form-group">
                            <label className="label">Quantity</label>
                            <input
                                className="input-field"
                                type="number"
                                step="any"
                                value={formData.quantity}
                                onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                                placeholder="0.001"
                                required
                            />
                        </div>

                        <button
                            type="submit"
                            className={`btn ${formData.side === 'BUY' ? 'btn-success' : 'btn-danger'}`}
                            disabled={loading}
                            style={{ marginTop: '1rem' }}
                        >
                            {loading ? 'Processing...' : `Place OCO ${formData.side}`}
                        </button>

                        <div style={{
                            padding: '1rem',
                            background: 'rgba(139, 92, 246, 0.1)',
                            borderRadius: 'var(--radius-sm)',
                            border: '1px solid var(--accent-secondary)',
                            fontSize: '0.75rem',
                            color: 'var(--text-secondary)'
                        }}>
                            <strong>ℹ️ OCO Order:</strong> Combines a Limit order (Take Profit) and a Stop-Limit order (Stop Loss). If one executes, the other is cancelled.
                        </div>
                    </form>
                </div>

                {/* Active Orders */}
                <div className="glass-panel" style={{ padding: '2rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                        <h2 style={{ margin: 0, fontSize: '1.5rem' }}>
                            Active OCO Orders
                        </h2>
                        <button className="btn btn-outline" onClick={fetchActiveOrders} style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}>
                            🔄 Refresh
                        </button>
                    </div>

                    {loadingOrders ? (
                        <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
                            <LoadingSpinner />
                        </div>
                    ) : activeOrders.length === 0 ? (
                        <div style={{
                            textAlign: 'center',
                            padding: '3rem',
                            color: 'var(--text-muted)',
                            fontSize: '0.875rem'
                        }}>
                            No active OCO orders
                        </div>
                    ) : (
                        <div style={{ overflowX: 'auto' }}>
                            <table className="table">
                                <thead>
                                    <tr>
                                        <th>Symbol</th>
                                        <th>Side</th>
                                        <th>Take Profit</th>
                                        <th>Stop Loss</th>
                                        <th>Quantity</th>
                                        <th>Action</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {activeOrders.map((order, index) => (
                                        <tr key={index}>
                                            <td style={{ fontWeight: 600, color: 'var(--accent-primary)' }}>
                                                {order.symbol}
                                            </td>
                                            <td>
                                                <span className={order.side === 'BUY' ? 'badge-success' : 'badge-danger'}>
                                                    {order.side}
                                                </span>
                                            </td>
                                            <td>{order.take_profit_price}</td>
                                            <td>{order.stop_loss_price}</td>
                                            <td>{order.quantity}</td>
                                            <td>
                                                <button
                                                    className="btn btn-danger"
                                                    style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}
                                                    onClick={() => handleCancelOrder(order.binance_order_list_id)}
                                                >
                                                    Cancel
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            </div>

            {/* Confirmation Modal */}
            <Modal
                isOpen={showConfirmModal}
                onClose={() => setShowConfirmModal(false)}
                title="Confirm OCO Order"
                onConfirm={confirmOrder}
                confirmText="Place Order"
            >
                <div style={{ fontSize: '0.875rem' }}>
                    <p>You are about to place a <strong>{formData.side}</strong> OCO order:</p>
                    <div style={{
                        background: 'rgba(30, 41, 59, 0.5)',
                        padding: '1rem',
                        borderRadius: 'var(--radius-sm)',
                        marginTop: '1rem'
                    }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Symbol:</span>
                            <strong>{formData.symbol}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Side:</span>
                            <strong style={{ color: formData.side === 'BUY' ? 'var(--success-color)' : 'var(--danger-color)' }}>
                                {formData.side}
                            </strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Take Profit:</span>
                            <strong>{formData.limitPrice}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Stop Trigger:</span>
                            <strong>{formData.stopPrice}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Stop Limit:</span>
                            <strong>{formData.stopLimitPrice}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Quantity:</span>
                            <strong>{formData.quantity}</strong>
                        </div>
                    </div>
                </div>
            </Modal>
        </div>
    );
};

export default OCO;
