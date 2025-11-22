import React, { useState, useEffect } from 'react';
import { systemApi } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';

const Logs = () => {
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [autoRefresh, setAutoRefresh] = useState(false);
    const [filter, setFilter] = useState('all');

    useEffect(() => {
        fetchLogs();
    }, []);

    useEffect(() => {
        if (autoRefresh) {
            const interval = setInterval(fetchLogs, 5000);
            return () => clearInterval(interval);
        }
    }, [autoRefresh]);

    const fetchLogs = async () => {
        try {
            const response = await systemApi.getLogs();
            setLogs(response.data.logs || []);
        } catch (error) {
            console.error('Error fetching logs:', error);
        } finally {
            setLoading(false);
        }
    };

    const getLogLevel = (log) => {
        if (log.toLowerCase().includes('error')) return 'error';
        if (log.toLowerCase().includes('warning')) return 'warning';
        if (log.toLowerCase().includes('info')) return 'info';
        return 'default';
    };

    const filteredLogs = logs.filter(log => {
        if (filter === 'all') return true;
        return getLogLevel(log) === filter;
    });

    return (
        <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
                <h1 style={{ margin: 0, fontSize: '2rem', fontFamily: 'Outfit, sans-serif' }}>
                    📝 System Logs
                </h1>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                    <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', cursor: 'pointer' }}>
                        <input
                            type="checkbox"
                            checked={autoRefresh}
                            onChange={(e) => setAutoRefresh(e.target.checked)}
                            style={{ cursor: 'pointer' }}
                        />
                        Auto-refresh
                    </label>
                    <button className="btn btn-outline" onClick={fetchLogs} style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}>
                        🔄 Refresh
                    </button>
                </div>
            </div>

            {/* Filter Buttons */}
            <div className="glass-panel" style={{ padding: '1rem', marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                    <button
                        className={filter === 'all' ? 'btn btn-primary' : 'btn btn-outline'}
                        onClick={() => setFilter('all')}
                        style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}
                    >
                        All ({logs.length})
                    </button>
                    <button
                        className={filter === 'info' ? 'btn btn-primary' : 'btn btn-outline'}
                        onClick={() => setFilter('info')}
                        style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}
                    >
                        Info ({logs.filter(l => getLogLevel(l) === 'info').length})
                    </button>
                    <button
                        className={filter === 'warning' ? 'btn btn-primary' : 'btn btn-outline'}
                        onClick={() => setFilter('warning')}
                        style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}
                    >
                        Warnings ({logs.filter(l => getLogLevel(l) === 'warning').length})
                    </button>
                    <button
                        className={filter === 'error' ? 'btn btn-primary' : 'btn btn-outline'}
                        onClick={() => setFilter('error')}
                        style={{ fontSize: '0.75rem', padding: '0.5rem 1rem' }}
                    >
                        Errors ({logs.filter(l => getLogLevel(l) === 'error').length})
                    </button>
                </div>
            </div>

            {/* Logs Display */}
            <div className="glass-panel" style={{ padding: '2rem' }}>
                {loading ? (
                    <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
                        <LoadingSpinner />
                    </div>
                ) : filteredLogs.length === 0 ? (
                    <div style={{
                        textAlign: 'center',
                        padding: '3rem',
                        color: 'var(--text-muted)',
                        fontSize: '0.875rem'
                    }}>
                        {filter === 'all' ? 'No logs available' : `No ${filter} logs found`}
                    </div>
                ) : (
                    <div style={{
                        fontFamily: 'monospace',
                        fontSize: '0.8125rem',
                        maxHeight: '600px',
                        overflowY: 'auto'
                    }}>
                        {filteredLogs.map((log, index) => {
                            const level = getLogLevel(log);
                            let bgColor = 'rgba(30, 41, 59, 0.3)';
                            let borderColor = 'var(--border-color)';
                            let textColor = 'var(--text-primary)';

                            if (level === 'error') {
                                bgColor = 'rgba(239, 68, 68, 0.1)';
                                borderColor = 'var(--danger-color)';
                                textColor = '#fca5a5';
                            } else if (level === 'warning') {
                                bgColor = 'rgba(245, 158, 11, 0.1)';
                                borderColor = 'var(--warning-color)';
                                textColor = '#fcd34d';
                            } else if (level === 'info') {
                                bgColor = 'rgba(59, 130, 246, 0.1)';
                                borderColor = 'var(--info-color)';
                                textColor = '#93c5fd';
                            }

                            return (
                                <div
                                    key={index}
                                    style={{
                                        padding: '0.75rem 1rem',
                                        marginBottom: '0.5rem',
                                        background: bgColor,
                                        borderLeft: `3px solid ${borderColor}`,
                                        borderRadius: 'var(--radius-sm)',
                                        color: textColor,
                                        wordBreak: 'break-word',
                                        transition: 'all var(--transition-fast)'
                                    }}
                                    onMouseEnter={(e) => {
                                        e.currentTarget.style.background = bgColor.replace('0.1', '0.15');
                                    }}
                                    onMouseLeave={(e) => {
                                        e.currentTarget.style.background = bgColor;
                                    }}
                                >
                                    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
                                        <span style={{
                                            fontSize: '1rem',
                                            minWidth: '20px'
                                        }}>
                                            {level === 'error' ? '❌' : level === 'warning' ? '⚠️' : level === 'info' ? 'ℹ️' : '📄'}
                                        </span>
                                        <span style={{ flex: 1, lineHeight: 1.6 }}>{log}</span>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>
        </div>
    );
};

export default Logs;
