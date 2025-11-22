import React, { useState, useEffect } from 'react';
import { validationApi } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';

const Settings = () => {
    const [connectionStatus, setConnectionStatus] = useState(null);
    const [loading, setLoading] = useState(false);
    const [notification, setNotification] = useState(null);

    useEffect(() => {
        checkApiStatus();
    }, []);

    const checkApiStatus = async () => {
        try {
            const response = await validationApi.getApiStatus();
            setConnectionStatus(response.data);
        } catch (error) {
            console.error('Error checking API status:', error);
        }
    };

    const testConnection = async () => {
        setLoading(true);
        try {
            const response = await validationApi.testConnection();
            setConnectionStatus(response.data);

            if (response.data.connected) {
                setNotification({
                    type: 'success',
                    message: 'Successfully connected to Binance API!'
                });
            } else {
                setNotification({
                    type: 'error',
                    message: response.data.message || 'Failed to connect to Binance API'
                });
            }
        } catch (error) {
            setNotification({
                type: 'error',
                message: 'Error testing connection: ' + (error.response?.data?.detail || error.message)
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <h1 style={{ marginBottom: '2rem', fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                ⚙️ Settings
            </h1>

            {notification && (
                <Notification
                    message={notification.message}
                    type={notification.type}
                    onClose={() => setNotification(null)}
                />
            )}

            {/* API Configuration */}
            <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2rem' }}>
                <h2 style={{ marginTop: 0, marginBottom: '1.5rem', fontSize: '1.5rem' }}>
                    API Configuration
                </h2>

                <div style={{ display: 'grid', gap: '1.5rem' }}>
                    {/* API Key Status */}
                    <div>
                        <label className="label">API Key Status</label>
                        <div style={{
                            padding: '1rem',
                            background: 'rgba(30, 41, 59, 0.5)',
                            borderRadius: 'var(--radius-sm)',
                            border: '1px solid var(--border-light)'
                        }}>
                            {connectionStatus ? (
                                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                    <div
                                        style={{
                                            width: '12px',
                                            height: '12px',
                                            borderRadius: '50%',
                                            backgroundColor: connectionStatus.configured
                                                ? 'var(--success-color)'
                                                : 'var(--danger-color)'
                                        }}
                                    />
                                    <div>
                                        <div style={{ fontWeight: 600 }}>
                                            {connectionStatus.configured ? 'Configured' : 'Not Configured'}
                                        </div>
                                        {connectionStatus.api_key_masked && (
                                            <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                                                Key: {connectionStatus.api_key_masked}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <LoadingSpinner size="sm" />
                            )}
                        </div>
                    </div>

                    {/* Test Connection Button */}
                    <div>
                        <button
                            className="btn btn-primary"
                            onClick={testConnection}
                            disabled={loading}
                            style={{ width: '100%' }}
                        >
                            {loading ? 'Testing Connection...' : '🔌 Test Connection'}
                        </button>
                    </div>

                    {/* Connection Details */}
                    {connectionStatus && connectionStatus.connected && (
                        <div style={{
                            padding: '1.5rem',
                            background: 'rgba(16, 185, 129, 0.1)',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid var(--success-color)'
                        }}>
                            <h3 style={{ marginTop: 0, marginBottom: '1rem', color: 'var(--success-color)' }}>
                                ✓ Connection Successful
                            </h3>

                            <div style={{ display: 'grid', gap: '0.75rem', fontSize: '0.875rem' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span style={{ color: 'var(--text-secondary)' }}>Account Type:</span>
                                    <span style={{ fontWeight: 600 }}>{connectionStatus.account_type}</span>
                                </div>

                                {connectionStatus.permissions && (
                                    <>
                                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                            <span style={{ color: 'var(--text-secondary)' }}>Can Trade:</span>
                                            <span className={connectionStatus.permissions.can_trade ? 'badge-success' : 'badge-danger'}>
                                                {connectionStatus.permissions.can_trade ? 'Yes' : 'No'}
                                            </span>
                                        </div>
                                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                            <span style={{ color: 'var(--text-secondary)' }}>Can Withdraw:</span>
                                            <span className={connectionStatus.permissions.can_withdraw ? 'badge-success' : 'badge-danger'}>
                                                {connectionStatus.permissions.can_withdraw ? 'Yes' : 'No'}
                                            </span>
                                        </div>
                                        <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                            <span style={{ color: 'var(--text-secondary)' }}>Can Deposit:</span>
                                            <span className={connectionStatus.permissions.can_deposit ? 'badge-success' : 'badge-danger'}>
                                                {connectionStatus.permissions.can_deposit ? 'Yes' : 'No'}
                                            </span>
                                        </div>
                                    </>
                                )}

                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span style={{ color: 'var(--text-secondary)' }}>Maker Commission:</span>
                                    <span style={{ fontWeight: 600 }}>{connectionStatus.maker_commission / 100}%</span>
                                </div>
                                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                    <span style={{ color: 'var(--text-secondary)' }}>Taker Commission:</span>
                                    <span style={{ fontWeight: 600 }}>{connectionStatus.taker_commission / 100}%</span>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Error Message */}
                    {connectionStatus && !connectionStatus.connected && connectionStatus.message && (
                        <div style={{
                            padding: '1.5rem',
                            background: 'rgba(239, 68, 68, 0.1)',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid var(--danger-color)'
                        }}>
                            <h3 style={{ marginTop: 0, marginBottom: '0.5rem', color: 'var(--danger-color)' }}>
                                ✗ Connection Failed
                            </h3>
                            <p style={{ margin: 0, fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                                {connectionStatus.message}
                            </p>
                        </div>
                    )}
                </div>
            </div>

            {/* Instructions */}
            <div className="glass-panel" style={{ padding: '2rem' }}>
                <h2 style={{ marginTop: 0, marginBottom: '1rem', fontSize: '1.25rem' }}>
                    📝 Setup Instructions
                </h2>
                <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    <p>To configure your Binance API keys:</p>
                    <ol style={{ paddingLeft: '1.5rem', margin: '1rem 0' }}>
                        <li>Create a <code style={{
                            background: 'rgba(59, 130, 246, 0.1)',
                            padding: '0.125rem 0.375rem',
                            borderRadius: '4px',
                            color: 'var(--accent-primary)'
                        }}>.env</code> file in the project root</li>
                        <li>Add your Binance API credentials:
                            <pre style={{
                                background: 'rgba(15, 23, 42, 0.8)',
                                padding: '1rem',
                                borderRadius: 'var(--radius-sm)',
                                marginTop: '0.5rem',
                                overflow: 'auto',
                                border: '1px solid var(--border-light)'
                            }}>
                                BINANCE_API_KEY=your_api_key_here{'\n'}BINANCE_API_SECRET=your_api_secret_here
                            </pre>
                        </li>
                        <li>Restart the backend server</li>
                        <li>Click "Test Connection" to verify</li>
                    </ol>
                    <p style={{ marginTop: '1rem', padding: '0.75rem', background: 'rgba(245, 158, 11, 0.1)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--warning-color)' }}>
                        <strong style={{ color: 'var(--warning-color)' }}>⚠️ Security Note:</strong> Never share your API keys. Keep your .env file secure and never commit it to version control.
                    </p>
                </div>
            </div>
        </div>
    );
};

export default Settings;
