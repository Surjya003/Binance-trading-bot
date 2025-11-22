import React, { useState, useEffect } from 'react';
import axios from 'axios';

const ConnectionStatus = () => {
    const [status, setStatus] = useState({
        api: 'checking',
        websocket: 'disconnected'
    });

    useEffect(() => {
        checkApiStatus();
        const interval = setInterval(checkApiStatus, 30000); // Check every 30 seconds
        return () => clearInterval(interval);
    }, []);

    const checkApiStatus = async () => {
        try {
            const response = await axios.get('http://localhost:8001/health');
            setStatus(prev => ({
                ...prev,
                api: response.data.status === 'healthy' ? 'connected' : 'error'
            }));
        } catch (error) {
            setStatus(prev => ({ ...prev, api: 'error' }));
        }
    };

    const getStatusColor = (statusType) => {
        switch (statusType) {
            case 'connected':
                return 'var(--success-color)';
            case 'error':
            case 'disconnected':
                return 'var(--danger-color)';
            case 'checking':
                return 'var(--warning-color)';
            default:
                return 'var(--text-muted)';
        }
    };

    const getStatusText = (statusType) => {
        switch (statusType) {
            case 'connected':
                return 'Connected';
            case 'error':
                return 'Error';
            case 'disconnected':
                return 'Disconnected';
            case 'checking':
                return 'Checking...';
            default:
                return 'Unknown';
        }
    };

    return (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div
                style={{
                    width: '8px',
                    height: '8px',
                    borderRadius: '50%',
                    backgroundColor: getStatusColor(status.api),
                    animation: status.api === 'connected' ? 'pulse 2s infinite' : 'none'
                }}
            />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                {getStatusText(status.api)}
            </span>
            <style>{`
                @keyframes pulse {
                    0%, 100% { opacity: 1; }
                    50% { opacity: 0.5; }
                }
            `}</style>
        </div>
    );
};

export default ConnectionStatus;
