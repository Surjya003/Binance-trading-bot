import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import ConnectionStatus from './ConnectionStatus';

const Layout = ({ children }) => {
    const location = useLocation();

    const navItems = [
        { path: '/', label: 'Dashboard', icon: '📊' },
        { path: '/market', label: 'Market Orders', icon: '⚡' },
        { path: '/limit', label: 'Limit Orders', icon: '📈' },
        { path: '/stop-limit', label: 'Stop-Limit', icon: '🎯' },
        { path: '/oco', label: 'OCO Orders', icon: '🔀' },
        { path: '/twap', label: 'TWAP Strategy', icon: '⏱️' },
        { path: '/grid', label: 'Grid Strategy', icon: '🕸️' },
        { path: '/logs', label: 'Logs', icon: '📝' },
        { path: '/settings', label: 'Settings', icon: '⚙️' },
    ];

    return (
        <div style={{ display: 'flex', minHeight: '100vh', position: 'relative', zIndex: 1 }}>
            {/* Sidebar */}
            <div style={{
                width: '280px',
                background: 'rgba(15, 23, 42, 0.8)',
                backdropFilter: 'blur(20px)',
                borderRight: '1px solid var(--border-light)',
                padding: '1.5rem',
                display: 'flex',
                flexDirection: 'column',
                position: 'sticky',
                top: 0,
                height: '100vh',
                overflowY: 'auto'
            }}>
                {/* Logo/Brand */}
                <div style={{
                    marginBottom: '2rem',
                    padding: '1rem',
                    background: 'var(--gradient-accent)',
                    borderRadius: 'var(--radius-md)',
                    textAlign: 'center'
                }}>
                    <div style={{
                        fontSize: '1.5rem',
                        fontWeight: 'bold',
                        fontFamily: 'Outfit, sans-serif',
                        color: 'white',
                        textShadow: '0 2px 10px rgba(0,0,0,0.3)'
                    }}>
                        ⚡ Binance Bot
                    </div>
                    <div style={{
                        fontSize: '0.75rem',
                        color: 'rgba(255,255,255,0.8)',
                        marginTop: '0.25rem',
                        fontWeight: 500
                    }}>
                        Professional Trading
                    </div>
                </div>

                {/* Connection Status */}
                <div style={{
                    padding: '0.75rem 1rem',
                    background: 'rgba(30, 41, 59, 0.5)',
                    borderRadius: 'var(--radius-sm)',
                    marginBottom: '1.5rem',
                    border: '1px solid var(--border-light)'
                }}>
                    <ConnectionStatus />
                </div>

                {/* Navigation */}
                <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
                    {navItems.map((item) => {
                        const isActive = location.pathname === item.path;
                        return (
                            <Link
                                key={item.path}
                                to={item.path}
                                style={{
                                    padding: '0.875rem 1.25rem',
                                    textDecoration: 'none',
                                    color: isActive ? 'white' : 'var(--text-secondary)',
                                    background: isActive ? 'var(--gradient-accent)' : 'transparent',
                                    borderRadius: 'var(--radius-sm)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: '0.875rem',
                                    transition: 'all var(--transition-base)',
                                    fontWeight: isActive ? 600 : 500,
                                    fontSize: '0.9rem',
                                    border: isActive ? 'none' : '1px solid transparent',
                                    boxShadow: isActive ? '0 4px 15px rgba(59, 130, 246, 0.3)' : 'none'
                                }}
                                onMouseEnter={(e) => {
                                    if (!isActive) {
                                        e.target.style.background = 'rgba(59, 130, 246, 0.1)';
                                        e.target.style.borderColor = 'var(--border-light)';
                                        e.target.style.transform = 'translateX(4px)';
                                    }
                                }}
                                onMouseLeave={(e) => {
                                    if (!isActive) {
                                        e.target.style.background = 'transparent';
                                        e.target.style.borderColor = 'transparent';
                                        e.target.style.transform = 'translateX(0)';
                                    }
                                }}
                            >
                                <span style={{ fontSize: '1.25rem' }}>{item.icon}</span>
                                {item.label}
                            </Link>
                        );
                    })}
                </nav>

                {/* Footer */}
                <div style={{
                    marginTop: 'auto',
                    paddingTop: '1rem',
                    borderTop: '1px solid var(--border-light)',
                    fontSize: '0.75rem',
                    color: 'var(--text-muted)',
                    textAlign: 'center'
                }}>
                    <div>v2.0.0</div>
                    <div style={{ marginTop: '0.25rem' }}>© 2024 Binance Bot</div>
                </div>
            </div>

            {/* Main Content */}
            <div style={{
                flex: 1,
                padding: '2.5rem',
                overflowY: 'auto',
                minHeight: '100vh'
            }}>
                {children}
            </div>
        </div>
    );
};

export default Layout;
