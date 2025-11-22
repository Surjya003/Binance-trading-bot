import React, { useState, useEffect } from 'react';
import { strategiesApi } from '../services/api';
import Notification from '../components/Notification';
import LoadingSpinner from '../components/LoadingSpinner';
import Modal from '../components/Modal';

const GridStrategy = () => {
    const [formData, setFormData] = useState({
        symbol: 'BTCUSDT',
        lower_price: '',
        upper_price: '',
        grid_levels: 5,
        quantity_per_order: ''
    });
    const [notification, setNotification] = useState(null);
    const [loading, setLoading] = useState(false);
    const [showConfirmModal, setShowConfirmModal] = useState(false);
    const [gridPreview, setGridPreview] = useState([]);

    // Calculate grid levels for preview
    useEffect(() => {
        if (formData.lower_price && formData.upper_price && formData.grid_levels) {
            const lower = parseFloat(formData.lower_price);
            const upper = parseFloat(formData.upper_price);
            const levels = parseInt(formData.grid_levels);

            if (lower > 0 && upper > lower && levels > 1) {
                const step = (upper - lower) / (levels - 1);
                const newGridPreview = [];
                for (let i = 0; i < levels; i++) {
                    newGridPreview.push({
                        price: lower + (i * step),
                        type: i < levels / 2 ? 'BUY' : 'SELL' // Simplified logic
                    });
                }
                setGridPreview(newGridPreview.reverse()); // Show highest price first
            } else {
                setGridPreview([]);
            }
        }
    }, [formData.lower_price, formData.upper_price, formData.grid_levels]);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!formData.quantity_per_order || parseFloat(formData.quantity_per_order) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid quantity' });
            return;
        }
        if (!formData.lower_price || !formData.upper_price || parseFloat(formData.lower_price) >= parseFloat(formData.upper_price)) {
            setNotification({ type: 'error', message: 'Invalid price range' });
            return;
        }
        setShowConfirmModal(true);
    };

    const startGrid = async () => {
        setLoading(true);
        setShowConfirmModal(false);
        try {
            await strategiesApi.setupGrid(formData);
            setNotification({ type: 'success', message: 'Grid strategy set up successfully!' });
        } catch (error) {
            setNotification({ type: 'error', message: error.response?.data?.detail || error.message });
        } finally {
            setLoading(false);
        }
    };

    const handleCancel = async () => {
        if (!window.confirm('Are you sure you want to cancel all grid orders?')) return;
        setLoading(true);
        try {
            await strategiesApi.cancelGrid({ symbol: formData.symbol });
            setNotification({ type: 'success', message: 'Grid orders canceled!' });
        } catch (error) {
            setNotification({ type: 'error', message: error.response?.data?.detail || error.message });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h1 style={{ marginBottom: '2rem', fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                🕸️ Grid Strategy
            </h1>

            {notification && (
                <Notification
                    message={notification.message}
                    type={notification.type}
                    onClose={() => setNotification(null)}
                />
            )}

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
                {/* Configuration Form */}
                <div className="glass-panel" style={{ padding: '2rem', height: 'fit-content' }}>
                    <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                        Configure Grid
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

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                            <div className="form-group">
                                <label className="label">Lower Price</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    step="any"
                                    value={formData.lower_price}
                                    onChange={(e) => setFormData({ ...formData, lower_price: e.target.value })}
                                    placeholder="40000"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label className="label">Upper Price</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    step="any"
                                    value={formData.upper_price}
                                    onChange={(e) => setFormData({ ...formData, upper_price: e.target.value })}
                                    placeholder="50000"
                                    required
                                />
                            </div>
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                            <div className="form-group">
                                <label className="label">Grid Levels</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    value={formData.grid_levels}
                                    onChange={(e) => setFormData({ ...formData, grid_levels: e.target.value })}
                                    placeholder="5"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label className="label">Qty per Order</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    step="any"
                                    value={formData.quantity_per_order}
                                    onChange={(e) => setFormData({ ...formData, quantity_per_order: e.target.value })}
                                    placeholder="0.001"
                                    required
                                />
                            </div>
                        </div>

                        <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
                            <button
                                type="submit"
                                className="btn btn-primary"
                                style={{ flex: 1 }}
                                disabled={loading}
                            >
                                {loading ? 'Processing...' : 'Start Grid'}
                            </button>
                            <button
                                type="button"
                                onClick={handleCancel}
                                className="btn btn-danger"
                                style={{ flex: 1 }}
                                disabled={loading}
                            >
                                Cancel Grid
                            </button>
                        </div>

                        <div style={{
                            padding: '1rem',
                            background: 'rgba(16, 185, 129, 0.1)',
                            borderRadius: 'var(--radius-sm)',
                            border: '1px solid var(--success-color)',
                            fontSize: '0.75rem',
                            color: 'var(--text-secondary)'
                        }}>
                            <strong>ℹ️ Grid Strategy:</strong> Places buy and sell orders at fixed intervals between the lower and upper price. Profits from market volatility.
                        </div>
                    </form>
                </div>

                {/* Grid Preview */}
                <div className="glass-panel" style={{ padding: '2rem', height: 'fit-content' }}>
                    <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                        Grid Preview
                    </h2>

                    {gridPreview.length > 0 ? (
                        <div style={{
                            display: 'flex',
                            flexDirection: 'column',
                            gap: '0.5rem',
                            maxHeight: '400px',
                            overflowY: 'auto'
                        }}>
                            {gridPreview.map((level, index) => (
                                <div key={index} style={{
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                    padding: '0.75rem',
                                    background: 'rgba(255, 255, 255, 0.03)',
                                    borderRadius: 'var(--radius-sm)',
                                    borderLeft: `4px solid ${level.type === 'BUY' ? 'var(--success-color)' : 'var(--danger-color)'}`
                                }}>
                                    <span style={{ fontWeight: 600 }}>
                                        {level.price.toFixed(2)}
                                    </span>
                                    <span className={level.type === 'BUY' ? 'badge-success' : 'badge-danger'} style={{ fontSize: '0.7rem' }}>
                                        {level.type}
                                    </span>
                                </div>
                            ))}

                            <div style={{
                                marginTop: '1rem',
                                padding: '1rem',
                                background: 'rgba(255, 255, 255, 0.05)',
                                borderRadius: 'var(--radius-sm)',
                                fontSize: '0.875rem'
                            }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                    <span>Total Investment:</span>
                                    <strong>
                                        {(parseFloat(formData.quantity_per_order) * parseFloat(formData.lower_price) * parseInt(formData.grid_levels)).toFixed(2)} USDT
                                    </strong>
                                </div>
                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span>Profit per Grid:</span>
                                    <strong style={{ color: 'var(--success-color)' }}>
                                        ~{((parseFloat(formData.upper_price) - parseFloat(formData.lower_price)) / parseInt(formData.grid_levels)).toFixed(2)} USDT
                                    </strong>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div style={{
                            textAlign: 'center',
                            padding: '3rem',
                            color: 'var(--text-muted)',
                            fontSize: '0.875rem'
                        }}>
                            Enter valid parameters to see grid preview
                        </div>
                    )}
                </div>
            </div>

            {/* Confirmation Modal */}
            <Modal
                isOpen={showConfirmModal}
                onClose={() => setShowConfirmModal(false)}
                title="Confirm Grid Strategy"
                onConfirm={startGrid}
                confirmText="Start Grid"
            >
                <div style={{ fontSize: '0.875rem' }}>
                    <p>You are about to start a Grid Strategy:</p>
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
                            <span style={{ color: 'var(--text-secondary)' }}>Range:</span>
                            <strong>{formData.lower_price} - {formData.upper_price}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Levels:</span>
                            <strong>{formData.grid_levels}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Qty/Order:</span>
                            <strong>{formData.quantity_per_order}</strong>
                        </div>
                    </div>
                </div>
            </Modal>
        </div>
    );
};

export default GridStrategy;
