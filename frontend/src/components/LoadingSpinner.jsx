import React from 'react';

const LoadingSpinner = ({ size = 'md' }) => {
    const sizeClass = size === 'sm' ? 'spinner-sm' : '';

    return (
        <div className={`spinner ${sizeClass}`} style={{ margin: '0 auto' }}></div>
    );
};

export default LoadingSpinner;
