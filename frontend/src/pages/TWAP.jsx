import React, { useState, useEffect } from 'react';
import { twapApi } from '../services/api';
import Modal from '../components/Modal';
import Notification from '../components/Notification';
import LoadingSpinner from '../components/LoadingSpinner';

const TWAP = () => {
    const [formData, setFormData] = useState({
        symbol: 'BTCUSDT',
        totalQuantity: '',
        numOrders: '10',
        durationMinutes: '60',
        side: 'BUY'
    });
    const [showConfirmModal, setShowConfirmModal] = useState(false);
    const [notification, setNotification] = useState(null);
    const [loading, setLoading] = useState(false);
    const [executions, setExecutions] = useState([]);
    const [loadingHistory, setLoadingHistory] = useState(true);

    useEffect(() => {
        fetchHistory();
        const interval = setInterval(fetchHistory, 5000); // Poll every 5 seconds
        return () => clearInterval(interval);
    }, []);

    const fetchHistory = async () => {
        try {
            const response = await twapApi.getHistory();
            setExecutions(response.data.data.executions || []);
        } catch (error) {
            console.error('Error fetching TWAP history:', error);
        } finally {
            setLoadingHistory(false);
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!formData.totalQuantity || parseFloat(formData.totalQuantity) <= 0) {
            setNotification({ type: 'error', message: 'Please enter a valid total quantity' });
            return;
        }
        if (!formData.numOrders || parseInt(formData.numOrders) <= 1) {
            setNotification({ type: 'error', message: 'Number of orders must be greater than 1' });
            return;
        }
        if (!formData.durationMinutes || parseInt(formData.durationMinutes) <= 0) {
            setNotification({ type: 'error', message: 'Duration must be positive' });
            return;
        }
        setShowConfirmModal(true);
    };

    const startExecution = async () => {
        setLoading(true);
        setShowConfirmModal(false);
        try {
            const payload = {
                symbol: formData.symbol,
                side: formData.side,
                total_quantity: parseFloat(formData.totalQuantity),
                num_orders: parseInt(formData.numOrders),
                duration_minutes: parseInt(formData.durationMinutes)
            };

            const response = await twapApi.start(payload);
            setNotification({
                type: 'success',
                message: `TWAP execution started! ID: ${response.data.data.execution_id}`
            });
            fetchHistory();
        } catch (error) {
            setNotification({
                type: 'error',
                message: error.response?.data?.detail || error.message
            });
        } finally {
            setLoading(false);
        }
    };

    const stopExecution = async (executionId) => {
        if (!window.confirm('Are you sure you want to stop this TWAP execution?')) return;

        try {
            await twapApi.stop(executionId);
            setNotification({ type: 'success', message: 'TWAP execution stopped successfully' });
            fetchHistory();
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
                ⏱️ TWAP Strategy
            </h1>

            {notification && (
                <Notification
                    message={notification.message}
                    type={notification.type}
                    onClose={() => setNotification(null)}
                />
            )}

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.5fr', gap: '2rem' }}>
                {/* Configuration Form */}
                <div className="glass-panel" style={{ padding: '2rem', height: 'fit-content' }}>
                    <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                        Configure TWAP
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
                            <label className="label">Total Quantity</label>
                            <input
                                className="input-field"
                                type="number"
                                step="any"
                                value={formData.totalQuantity}
                                onChange={(e) => setFormData({ ...formData, totalQuantity: e.target.value })}
                                placeholder="Total amount to trade"
                                required
                            />
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                            <div className="form-group">
                                <label className="label">Number of Orders</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    value={formData.numOrders}
                                    onChange={(e) => setFormData({ ...formData, numOrders: e.target.value })}
                                    placeholder="10"
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label className="label">Duration (Minutes)</label>
                                <input
                                    className="input-field"
                                    type="number"
                                    value={formData.durationMinutes}
                                    onChange={(e) => setFormData({ ...formData, durationMinutes: e.target.value })}
                                    placeholder="60"
                                    required
                                />
                            </div>
                        </div>

                        <div style={{
                            padding: '1rem',
                            background: 'rgba(255, 255, 255, 0.05)',
                            borderRadius: 'var(--radius-sm)',
                            fontSize: '0.875rem'
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                <span>Order Size:</span>
                                <strong>
                                    {formData.totalQuantity && formData.numOrders ?
                                        (parseFloat(formData.totalQuantity) / parseInt(formData.numOrders)).toFixed(4) : '-'}
                                </strong>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span>Interval:</span>
                                <strong>
                                    {formData.durationMinutes && formData.numOrders ?
                                        ((parseInt(formData.durationMinutes) * 60) / parseInt(formData.numOrders)).toFixed(1) + 's' : '-'}
                                </strong>
                            </div>
                        </div>

                        <button
                            type="submit"
                            className={`btn ${formData.side === 'BUY' ? 'btn-success' : 'btn-danger'}`}
                            disabled={loading}
                            style={{ marginTop: '1rem' }}
                        >
                            {loading ? 'Starting...' : `Start TWAP Execution`}
                        </button>

                        <div style={{
                            padding: '1rem',
                            background: 'rgba(236, 72, 153, 0.1)',
                            borderRadius: 'var(--radius-sm)',
                            border: '1px solid var(--accent-tertiary)',
                            fontSize: '0.75rem',
                            color: 'var(--text-secondary)'
                        }}>
                            <strong>ℹ️ TWAP Strategy:</strong> Splits a large order into smaller chunks executed over time to minimize market impact.
                        </div>
                    </form>
                </div>

                {/* Execution History */}
                <div className="glass-panel" style={{ padding: '2rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                        <h2 style={{ margin: 0, fontSize: '1.5rem' }}>
                            Executions
                        </h2>
                        <button className="btn btn-outline" onClick={fetchHistory} style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}>
                            🔄 Refresh
                        </button>
                    </div>

                    {loadingHistory ? (
                        <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
                            <LoadingSpinner />
                        </div>
                    ) : executions.length === 0 ? (
                        <div style={{
                            textAlign: 'center',
                            padding: '3rem',
                            color: 'var(--text-muted)',
                            fontSize: '0.875rem'
                        }}>
                            No TWAP executions found
                        </div>
                    ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                            {executions.map((exec) => (
                                <div key={exec.execution_id} style={{
                                    background: 'rgba(255, 255, 255, 0.03)',
                                    borderRadius: 'var(--radius-sm)',
                                    padding: '1rem',
                                    border: '1px solid rgba(255, 255, 255, 0.05)'
                                }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                            <span style={{ fontWeight: 600, color: 'var(--accent-primary)' }}>{exec.symbol}</span>
                                            <span className={exec.side === 'BUY' ? 'badge-success' : 'badge-danger'} style={{ fontSize: '0.7rem' }}>
                                                {exec.side}
                                            </span>
                                            <span className={
                                                exec.status === 'RUNNING' ? 'badge-warning' :
                                                    exec.status === 'COMPLETED' ? 'badge-success' :
                                                        'badge-danger'
                                            } style={{ fontSize: '0.7rem' }}>
                                                {exec.status}
                                            </span>
                                        </div>
                                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                                            {new Date(exec.start_time).toLocaleString()}
                                        </div>
                                    </div>

                                    <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', marginBottom: '0.75rem' }}>
                                        <span>Progress: {exec.executed_quantity} / {exec.total_quantity}</span>
                                        <span>{exec.progress_percent}%</span>
                                    </div>

                                    <div style={{
                                        width: '100%',
                                        height: '6px',
                                        background: 'rgba(255, 255, 255, 0.1)',
                                        borderRadius: '3px',
                                        overflow: 'hidden',
                                        marginBottom: '0.75rem'
                                    }}>
                                        <div style={{
                                            width: `${exec.progress_percent}%`,
                                            height: '100%',
                                            background: 'var(--accent-primary)',
                                            transition: 'width 0.3s ease'
                                        }} />
                                    </div>

                                    {exec.status === 'RUNNING' && (
                                        <button
                                            className="btn btn-danger"
                                            style={{ width: '100%', padding: '0.5rem', fontSize: '0.875rem' }}
                                            onClick={() => stopExecution(exec.execution_id)}
                                        >
                                            Stop Execution
                                        </button>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            {/* Confirmation Modal */}
            <Modal
                isOpen={showConfirmModal}
                onClose={() => setShowConfirmModal(false)}
                title="Confirm TWAP Execution"
                onConfirm={startExecution}
                confirmText="Start Execution"
            >
                <div style={{ fontSize: '0.875rem' }}>
                    <p>You are about to start a TWAP execution:</p>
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
                            <span style={{ color: 'var(--text-secondary)' }}>Total Quantity:</span>
                            <strong>{formData.totalQuantity}</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Duration:</span>
                            <strong>{formData.durationMinutes} minutes</strong>
                        </div>
                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>Orders:</span>
                            <strong>{formData.numOrders}</strong>
                        </div>
                    </div>
                </div>
            </Modal>
        </div>
    );
};

export default TWAP;
