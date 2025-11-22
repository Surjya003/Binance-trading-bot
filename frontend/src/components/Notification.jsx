import React, { useEffect } from 'react';

const Notification = ({ message, type = 'info', onClose, duration = 3000 }) => {
    useEffect(() => {
        if (duration > 0) {
            const timer = setTimeout(() => {
                onClose();
            }, duration);
            return () => clearTimeout(timer);
        }
    }, [duration, onClose]);

    const typeClass = `notification-${type}`;

    return (
        <div className={`notification ${typeClass}`}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem' }}>
                <div style={{ flex: 1 }}>
                    <strong>{type === 'success' ? '✓ Success' : type === 'error' ? '✗ Error' : 'ℹ Info'}</strong>
                    <p style={{ margin: '0.25rem 0 0 0', fontSize: '0.875rem' }}>{message}</p>
                </div>
                <button
                    onClick={onClose}
                    style={{
                        background: 'none',
                        border: 'none',
                        color: 'white',
                        cursor: 'pointer',
                        fontSize: '1.25rem',
                        padding: '0',
                        lineHeight: 1
                    }}
                >
                    ×
                </button>
            </div>
        </div>
    );
};

export default Notification;
