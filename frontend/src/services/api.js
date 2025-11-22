import axios from 'axios';

const API_URL = 'http://localhost:8001/api';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add response interceptor for better error handling
api.interceptors.response.use(
    (response) => response,
    (error) => {
        console.error('API Error:', error.response?.data || error.message);
        return Promise.reject(error);
    }
);

export const ordersApi = {
    placeMarketOrder: (data) => api.post('/orders/market', data),
    placeLimitOrder: (data) => api.post('/orders/limit', data),
    cancelOrder: (data) => api.post('/orders/cancel', data),
    getHistory: () => api.get('/orders/history'),
};

export const strategiesApi = {
    setupGrid: (data) => api.post('/strategies/grid/setup', data),
    cancelGrid: (data) => api.post('/strategies/grid/cancel', data),
};

export const stopLimitApi = {
    placeOrder: (data) => api.post('/stop-limit/place', data),
    getActiveOrders: () => api.get('/stop-limit/active'),
    cancelOrder: (orderId) => api.delete(`/stop-limit/cancel/${orderId}`),
};

export const ocoApi = {
    placeOrder: (data) => api.post('/oco/place', data),
    getActiveOrders: () => api.get('/oco/active'),
    cancelOrder: (orderId) => api.delete(`/oco/cancel/${orderId}`),
};

export const twapApi = {
    start: (data) => api.post('/twap/start', data),
    getStatus: (executionId) => api.get(`/twap/status/${executionId}`),
    stop: (executionId) => api.post(`/twap/stop/${executionId}`),
    getHistory: () => api.get('/twap/history'),
};

export const systemApi = {
    getLogs: () => api.get('/system/logs'),
};

export const walletApi = {
    getBalance: () => api.get('/wallet/balance'),
    getStatistics: () => api.get('/wallet/statistics'),
};

export const validationApi = {
    testConnection: () => api.get('/validation/test-connection'),
    getApiStatus: () => api.get('/validation/api-status'),
};

export const healthApi = {
    check: () => axios.get('http://localhost:8001/health'),
};

export default api;
