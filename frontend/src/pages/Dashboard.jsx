import React, { useState, useEffect } from 'react';
import { walletApi, ordersApi } from '../services/api';
import Chart from '../components/Chart';
import LoadingSpinner from '../components/LoadingSpinner';

const Dashboard = () => {
    const [balance, setBalance] = useState({ total: 0, assets: [] });
    const [statistics, setStatistics] = useState(null);
    const [activeOrders, setActiveOrders] = useState(0);
    const [loading, setLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchDashboardData();
        // Auto-refresh every 30 seconds
        const interval = setInterval(fetchDashboardData, 30000);
        return () => clearInterval(interval);
    }, []);

    const fetchDashboardData = async () => {
        try {
            setError(null);
            const [balanceRes, statsRes, ordersRes] = await Promise.all([
                walletApi.getBalance(),
                walletApi.getStatistics(),
                ordersApi.getHistory()
            ]);

            setBalance({
                total: balanceRes.data.total_balance_usdt,
                assets: balanceRes.data.balances
            });

            setStatistics(statsRes.data);

            // Count active orders (not filled or canceled)
            const active = ordersRes.data.filter(
                order => order.status !== 'FILLED' && order.status !== 'CANCELED'
            ).length;
            setActiveOrders(active);

        } catch (error) {
            console.error('Error fetching dashboard data:', error);
            const errorMsg = error.response?.data?.detail || error.message;

            // Check for specific errors
            if (errorMsg.includes('Timestamp')) {
                setError('⏰ Time Sync Error: Your system clock is out of sync with Binance servers. Please synchronize your system time.');
            } else if (errorMsg.includes('Not Found') || error.response?.status === 404) {
                setError('🔄 Backend Restart Required: Please restart your backend server to load new endpoints.');
            } else if (!error.response) {
                setError('🔌 Connection Error: Cannot connect to backend server. Make sure it\'s running on port 8000.');
            } else {
                setError(`❌ Error: ${errorMsg}`);
            }
        } finally {
            setLoading(false);
            setRefreshing(false);
        }
    };

    const handleRefresh = () => {
        setRefreshing(true);
        fetchDashboardData();
    };

    if (loading) {
        return (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '400px' }}>
                <LoadingSpinner />
            </div>
        );
    }

    if (error) {
        return (
            <div>
                <h1 style={{ marginBottom: '2rem', fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                    📊 Dashboard
                </h1>
                <div className="glass-panel" style={{
                    padding: '3rem',
                    textAlign: 'center',
                    background: 'rgba(239, 68, 68, 0.1)',
                    border: '2px solid var(--danger-color)'
                }}>
                    <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>⚠️</div>
                    <h2 style={{ color: 'var(--danger-color)', marginBottom: '1rem' }}>
                        Dashboard Error
                    </h2>
                    <p style={{ fontSize: '1rem', marginBottom: '2rem', color: 'var(--text-primary)' }}>
                        {error}
                    </p>
                    <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                        <button className="btn btn-primary" onClick={handleRefresh}>
                            🔄 Try Again
                        </button>
                        {error.includes('Restart') && (
                            <div style={{
                                width: '100%',
                                marginTop: '1rem',
                                padding: '1rem',
                                background: 'rgba(30, 41, 59, 0.5)',
                                borderRadius: 'var(--radius-sm)',
                                textAlign: 'left'
                            }}>
                                <strong>How to restart backend:</strong>
                                <pre style={{
                                    marginTop: '0.5rem',
                                    padding: '0.75rem',
                                    background: 'rgba(15, 23, 42, 0.8)',
                                    borderRadius: 'var(--radius-sm)',
                                    fontSize: '0.875rem'
                                }}>
                                    python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
                                </pre>
                            </div>
                        )}
                        {error.includes('Time Sync') && (
                            <div style={{
                                width: '100%',
                                marginTop: '1rem',
                                padding: '1rem',
                                background: 'rgba(30, 41, 59, 0.5)',
                                borderRadius: 'var(--radius-sm)',
                                textAlign: 'left'
                            }}>
                                <strong>How to fix time sync (Windows):</strong>
                                <pre style={{
                                    marginTop: '0.5rem',
                                    padding: '0.75rem',
                                    background: 'rgba(15, 23, 42, 0.8)',
                                    borderRadius: 'var(--radius-sm)',
                                    fontSize: '0.875rem'
                                }}>
                                    w32tm /resync
                                </pre>
                                <p style={{ fontSize: '0.875rem', marginTop: '0.5rem', color: 'var(--text-muted)' }}>
                                    Or: Settings → Time & Language → Sync now
                                </p>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        );
    }

    const change24h = statistics?.change_24h_percent || 0;
    const isPositive = change24h >= 0;

    return (
        <div>
            {/* Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
                <h1 style={{ margin: 0, fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                    📊 Dashboard
                </h1>
                <button
                    className="btn btn-outline"
                    onClick={handleRefresh}
                    disabled={refreshing}
                    style={{ minWidth: '120px' }}
                >
                    {refreshing ? '🔄 Refreshing...' : '🔄 Refresh'}
                </button>
            </div>

            {/* Stats Cards */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
                gap: '1.5rem',
                marginBottom: '2rem'
            }}>
                {/* Total Balance Card */}
                <div className="glass-panel" style={{ padding: '1.5rem', position: 'relative', overflow: 'hidden' }}>
                    <div style={{
                        position: 'absolute',
                        top: '-20px',
                        right: '-20px',
                        fontSize: '4rem',
                        opacity: 0.1
                    }}>💰</div>
                    <h3 style={{
                        color: 'var(--text-secondary)',
                        marginTop: 0,
                        marginBottom: '0.5rem',
                        fontSize: '0.875rem',
                        textTransform: 'uppercase',
                        letterSpacing: '0.5px',
                        fontWeight: 600
                    }}>
                        Total Balance
                    </h3>
                    <div style={{
                        fontSize: '2.25rem',
                        fontWeight: 'bold',
                        fontFamily: 'Outfit, sans-serif',
                        background: 'var(--gradient-accent)',
                        WebkitBackgroundClip: 'text',
                        WebkitTextFillColor: 'transparent',
                        marginBottom: '0.5rem'
                    }}>
                        ${balance.total?.toFixed(2) || '0.00'}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        USDT Equivalent
                    </div>
                </div>

                {/* Active Orders Card */}
                <div className="glass-panel" style={{ padding: '1.5rem', position: 'relative', overflow: 'hidden' }}>
                    <div style={{
                        position: 'absolute',
                        top: '-20px',
                        right: '-20px',
                        fontSize: '4rem',
                        opacity: 0.1
                    }}>📋</div>
                    <h3 style={{
                        color: 'var(--text-secondary)',
                        marginTop: 0,
                        marginBottom: '0.5rem',
                        fontSize: '0.875rem',
                        textTransform: 'uppercase',
                        letterSpacing: '0.5px',
                        fontWeight: 600
                    }}>
                        Active Orders
                    </h3>
                    <div style={{
                        fontSize: '2.25rem',
                        fontWeight: 'bold',
                        fontFamily: 'Outfit, sans-serif',
                        color: activeOrders > 0 ? 'var(--info-color)' : 'var(--text-secondary)'
                    }}>
                        {activeOrders}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        Pending Execution
                    </div>
                </div>

                {/* 24h Change Card */}
                <div className="glass-panel" style={{ padding: '1.5rem', position: 'relative', overflow: 'hidden' }}>
                    <div style={{
                        position: 'absolute',
                        top: '-20px',
                        right: '-20px',
                        fontSize: '4rem',
                        opacity: 0.1
                    }}>{isPositive ? '📈' : '📉'}</div>
                    <h3 style={{
                        color: 'var(--text-secondary)',
                        marginTop: 0,
                        marginBottom: '0.5rem',
                        fontSize: '0.875rem',
                        textTransform: 'uppercase',
                        letterSpacing: '0.5px',
                        fontWeight: 600
                    }}>
                        24h Change
                    </h3>
                    <div style={{
                        fontSize: '2.25rem',
                        fontWeight: 'bold',
                        fontFamily: 'Outfit, sans-serif',
                        color: isPositive ? 'var(--success-color)' : 'var(--danger-color)'
                    }}>
                        {isPositive ? '+' : ''}{change24h.toFixed(2)}%
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                        Portfolio Performance
                    </div>
                </div>
            </div>

            {/* Portfolio Breakdown */}
            {balance.assets && balance.assets.length > 0 && (
                <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2rem' }}>
                    <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                        💼 Portfolio Breakdown
                    </h2>
                    <div style={{ overflowX: 'auto' }}>
                        <table className="table">
                            <thead>
                                <tr>
                                    <th>Asset</th>
                                    <th>Free</th>
                                    <th>Locked</th>
                                    <th>Total</th>
                                    <th style={{ textAlign: 'right' }}>USDT Value</th>
                                </tr>
                            </thead>
                            <tbody>
                                {balance.assets
                                    .sort((a, b) => (b.usdt_value || 0) - (a.usdt_value || 0))
                                    .slice(0, 10)
                                    .map((asset, index) => (
                                        <tr key={index}>
                                            <td>
                                                <span style={{ fontWeight: 600, color: 'var(--accent-primary)' }}>
                                                    {asset.asset}
                                                </span>
                                            </td>
                                            <td>{parseFloat(asset.free).toFixed(8)}</td>
                                            <td>{parseFloat(asset.locked).toFixed(8)}</td>
                                            <td style={{ fontWeight: 600 }}>
                                                {asset.total || (parseFloat(asset.free) + parseFloat(asset.locked)).toFixed(8)}
                                            </td>
                                            <td style={{ textAlign: 'right', fontWeight: 600 }}>
                                                ${asset.usdt_value?.toFixed(2) || '0.00'}
                                            </td>
                                        </tr>
                                    ))}
                            </tbody>
                        </table>
                    </div>
                    {balance.assets.length > 10 && (
                        <div style={{
                            marginTop: '1rem',
                            textAlign: 'center',
                            fontSize: '0.875rem',
                            color: 'var(--text-muted)'
                        }}>
                            Showing top 10 assets by value
                        </div>
                    )}
                </div>
            )}

            {/* Chart Section */}
            <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '2rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                    <h2 style={{ margin: 0, fontSize: '1.25rem' }}>
                        📈 BTC/USDT Chart
                    </h2>
                    <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
                        1 Minute Interval
                    </div>
                </div>
                <Chart symbol="BTCUSDT" interval="1m" />
            </div>
        </div>
    );
};

export default Dashboard;
