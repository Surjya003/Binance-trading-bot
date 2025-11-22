import React, { useState, useEffect } from 'react';
import { ordersApi } from '../services/api';
import Modal from '../components/Modal';
import Notification from '../components/Notification';
import LoadingSpinner from '../components/LoadingSpinner';

const MarketOrders = () => {
    const [formData, setFormData] = useState({
        symbol: 'BTCUSDT',
        quantity: '',
        side: 'BUY'
    });
    const [showConfirmModal, setShowConfirmModal] = useState(false);
    const [notification, setNotification] = useState(null);
    const [loading, setLoading] = useState(false);
    const [orderHistory, setOrderHistory] = useState([]);
    const [loadingHistory, setLoadingHistory] = useState(true);

    useEffect(() => {
        fetchOrderHistory();
    }, []);

    const fetchOrderHistory = async () => {
        try {
            const response = await ordersApi.getHistory();
            setOrderHistory(response.data.filter(order => order.type === 'MARKET'));
        } catch (error) {
            console.error('Error fetching order history:', error);
        } finally {
            setLoadingHistory(false);
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!formData.quantity || parseFloat(formData.quantity) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid quantity' });
            return;
        }
        setShowConfirmModal(true);
    };

    const confirmOrder = async () => {
        setLoading(true);
        setShowConfirmModal(false);
        try {
            const response = await ordersApi.placeMarketOrder(formData);
            setNotification({
                type: 'success',
                message: `Market order placed successfully! Order ID: ${response.data.order.orderId}`
            });
            setFormData({ ...formData, quantity: '' });
            fetchOrderHistory();
        } catch (error) {
            setNotification({
                type: 'error',
                message: error.response?.data?.detail || error.message
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h1 style={{ marginBottom: '2rem', fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                ⚡ Market Orders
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
                        Place Order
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
                            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem' }}>
                                Amount of {formData.symbol.replace('USDT', '')} to {formData.side.toLowerCase()}
                            </div>
                        </div>

                        <button
                            type="submit"
                            className={`btn ${formData.side === 'BUY' ? 'btn-success' : 'btn-danger'}`}
                            disabled={loading}
                            style={{ marginTop: '1rem' }}
                        >
                            {loading ? 'Processing...' : `${formData.side} at Market Price`}
                        </button>

                        <div style={{
                            padding: '1rem',
                            background: 'rgba(245, 158, 11, 0.1)',
                            borderRadius: 'var(--radius-sm)',
                            border: '1px solid var(--warning-color)',
                            fontSize: '0.75rem',
                            color: 'var(--text-secondary)'
                        }}>
                            <strong style={{ color: 'var(--warning-color)' }}>⚠️ Market Order:</strong> Executes immediately at the best available price. Price may vary from current market price.
                        </div>
                    </form>
                </div>

                {/* Order History */}
                <div className="glass-panel" style={{ padding: '2rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                        <h2 style={{ margin: 0, fontSize: '1.5rem' }}>
                            Order History
                        </h2>
                        <button className="btn btn-outline" onClick={fetchOrderHistory} style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}>
                            🔄 Refresh
                        </button>
                    </div>

                    {loadingHistory ? (
                        <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
                            <LoadingSpinner />
                        </div>
                    ) : orderHistory.length === 0 ? (
                        <div style={{
                            textAlign: 'center',
                            padding: '3rem',
                            color: 'var(--text-muted)',
                            fontSize: '0.875rem'
                        }}>
                            No market orders yet
                        </div>
                    ) : (
                        <div style={{ overflowX: 'auto' }}>
                            <table className="table">
                                <thead>
                                    <tr>
                                        <th>Symbol</th>
                                        <th>Side</th>
                                        <th>Quantity</th>
                                        <th>Status</th>
                                        <th>Time</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {orderHistory.slice(0, 10).map((order, index) => (
                                        <tr key={index}>
                                            <td style={{ fontWeight: 600, color: 'var(--accent-primary)' }}>
                                                {order.symbol}
                                            </td>
                                            <td>
                                                <span className={order.side === 'BUY' ? 'badge-success' : 'badge-danger'}>
                                                    {order.side}
                                                </span>
                                            </td>
                                            <td>{order.quantity}</td>
                                            <td>
                                                <span className={
                                                    order.status === 'FILLED' ? 'badge-success' :
                                                        order.status === 'CANCELED' ? 'badge-danger' :
                                                            'badge-warning'
                                                }>
                                                    {order.status}
                                                </span>
                                            </td>
                                            <td style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                                {new Date(order.timestamp).toLocaleString()}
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
                title="Confirm Market Order"
                onConfirm={confirmOrder}
                confirmText="Place Order"
            >
                <div style={{ fontSize: '0.875rem' }}>
                    <p>You are about to place a <strong>{formData.side}</strong> market order:</p>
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
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Quantity:</span>
                            <strong>{formData.quantity}</strong>
                        </div>
                    </div>
                    <p style={{ marginTop: '1rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        This order will execute immediately at the best available market price.
                    </p>
                </div>
            </Modal>
        </div>
    );
};

export default MarketOrders;
