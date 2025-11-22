// API Base URL
const API_BASE = 'http://localhost:5000/api';

// DOM Elements
const tabContents = document.querySelectorAll('.tab-content');
const navItems = document.querySelectorAll('.nav-item');
const currentTabTitle = document.getElementById('current-tab-title');
const terminalLog = document.getElementById('terminalLog');
const logsContent = document.getElementById('logs-content');

// Update active tab
function updateActiveTab(tabName) {
    // Update nav items
    navItems.forEach(item => {
        if (item.dataset.tab === tabName) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
    
    // Update tab content
    tabContents.forEach(tab => {
        if (tab.id === `${tabName}-tab`) {
            tab.classList.add('active');
        } else {
            tab.classList.remove('active');
        }
    });
    
    // Update title
    const titles = {
        'dashboard': 'Dashboard',
        'market': 'Market Orders',
        'limit': 'Limit Orders',
        'grid': 'Grid Strategy',
        'logs': 'Bot Logs'
    };
    
    currentTabTitle.textContent = titles[tabName] || 'Dashboard';
    
    // Load data for the active tab
    switch(tabName) {
        case 'dashboard':
            loadDashboardData();
            break;
        case 'logs':
            loadLogs();
            break;
    }
}

// Navigation event listeners
navItems.forEach(item => {
    item.addEventListener('click', () => {
        const tabName = item.dataset.tab;
        updateActiveTab(tabName);
    });
});

// Load dashboard data
async function loadDashboardData() {
    try {
        // Load BTC price
        const priceResponse = await fetch(`${API_BASE}/market-price/BTCUSDT`);
        if (priceResponse.ok) {
            const priceData = await priceResponse.json();
            document.getElementById('btc-price').textContent = `$${parseFloat(priceData.price).toFixed(2)}`;
        }
        
        // Simulate other data
        document.getElementById('total-balance').textContent = '$12,450.75';
        document.getElementById('active-grids').textContent = '3';
        document.getElementById('price-change').textContent = '+2.4%';
        
        // Add sample log entries
        addLogEntry("[INFO] Dashboard data loaded");
    } catch (error) {
        addLogEntry(`[ERROR] Failed to load dashboard data: ${error.message}`);
    }
}

// Add log entry to terminal
function addLogEntry(message) {
    const now = new Date();
    const timestamp = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`;
    
    const logEntry = document.createElement('div');
    logEntry.className = 'log-entry';
    
    const timestampEl = document.createElement('div');
    timestampEl.className = 'timestamp';
    timestampEl.textContent = timestamp;
    
    const messageEl = document.createElement('div');
    
    if (message.includes('[INFO]')) {
        messageEl.className = 'log-info';
    } else if (message.includes('[WARNING]')) {
        messageEl.className = 'log-warning';
    } else if (message.includes('[ERROR]')) {
        messageEl.className = 'log-error';
    } else if (message.includes('[SUCCESS]') || message.includes('[BUY]') || message.includes('[SELL]')) {
        messageEl.className = 'log-success';
    }
    
    messageEl.textContent = message;
    
    logEntry.appendChild(timestampEl);
    logEntry.appendChild(messageEl);
    
    // Add to terminal
    terminalLog.appendChild(logEntry);
    terminalLog.scrollTop = terminalLog.scrollHeight;
    
    // Also add to logs tab if it exists
    if (logsContent) {
        const logsEntry = logEntry.cloneNode(true);
        logsContent.appendChild(logsEntry);
        logsContent.scrollTop = logsContent.scrollHeight;
    }
}

// Load logs
async function loadLogs() {
    try {
        const response = await fetch(`${API_BASE}/logs`);
        if (response.ok) {
            const data = await response.json();
            logsContent.innerHTML = '';
            data.logs.forEach(log => {
                const logElement = document.createElement('div');
                logElement.className = 'log-entry';
                logElement.textContent = log;
                logsContent.appendChild(logElement);
            });
            logsContent.scrollTop = logsContent.scrollHeight;
        }
    } catch (error) {
        addLogEntry(`[ERROR] Failed to load logs: ${error.message}`);
    }
}

// Form submission handlers
document.getElementById('market-order-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const symbol = document.getElementById('market-symbol').value;
    const quantity = document.getElementById('market-quantity').value;
    const side = document.getElementById('market-side').value;
    
    const responseContainer = document.getElementById('market-response');
    
    try {
        const response = await fetch(`${API_BASE}/market-order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symbol, quantity, side })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseContainer.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle"></i>
                    <div>
                        <strong>Success!</strong>
                        <p>Market order placed successfully.</p>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                </div>
            `;
            addLogEntry(`[SUCCESS] Market order placed: ${side} ${quantity} ${symbol}`);
        } else {
            responseContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <strong>Error!</strong>
                        <p>${data.error || 'Failed to place market order.'}</p>
                    </div>
                </div>
            `;
            addLogEntry(`[ERROR] Market order failed: ${data.error}`);
        }
    } catch (error) {
        responseContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <div>
                    <strong>Error!</strong>
                    <p>${error.message}</p>
                </div>
            </div>
        `;
        addLogEntry(`[ERROR] Market order failed: ${error.message}`);
    }
});

document.getElementById('limit-order-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const symbol = document.getElementById('limit-symbol').value;
    const quantity = document.getElementById('limit-quantity').value;
    const price = document.getElementById('limit-price').value;
    const side = document.getElementById('limit-side').value;
    
    const responseContainer = document.getElementById('limit-response');
    
    try {
        const response = await fetch(`${API_BASE}/limit-order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symbol, quantity, price, side })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseContainer.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle"></i>
                    <div>
                        <strong>Success!</strong>
                        <p>Limit order placed successfully.</p>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                </div>
            `;
            addLogEntry(`[SUCCESS] Limit order placed: ${side} ${quantity} ${symbol} at ${price}`);
        } else {
            responseContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <strong>Error!</strong>
                        <p>${data.error || 'Failed to place limit order.'}</p>
                    </div>
                </div>
            `;
            addLogEntry(`[ERROR] Limit order failed: ${data.error}`);
        }
    } catch (error) {
        responseContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <div>
                    <strong>Error!</strong>
                    <p>${error.message}</p>
                </div>
            </div>
        `;
        addLogEntry(`[ERROR] Limit order failed: ${error.message}`);
    }
});

document.getElementById('cancel-order-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const symbol = document.getElementById('cancel-symbol').value;
    const orderId = document.getElementById('cancel-order-id').value;
    
    const responseContainer = document.getElementById('cancel-response');
    
    try {
        const response = await fetch(`${API_BASE}/cancel-order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symbol, order_id: orderId })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseContainer.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle"></i>
                    <div>
                        <strong>Success!</strong>
                        <p>Order cancelled successfully.</p>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                </div>
            `;
            addLogEntry(`[SUCCESS] Order cancelled: ${orderId} for ${symbol}`);
        } else {
            responseContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <strong>Error!</strong>
                        <p>${data.error || 'Failed to cancel order.'}</p>
                    </div>
                </div>
            `;
            addLogEntry(`[ERROR] Order cancellation failed: ${data.error}`);
        }
    } catch (error) {
        responseContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <div>
                    <strong>Error!</strong>
                    <p>${error.message}</p>
                </div>
            </div>
        `;
        addLogEntry(`[ERROR] Order cancellation failed: ${error.message}`);
    }
});

document.getElementById('grid-setup-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const symbol = document.getElementById('grid-symbol').value;
    const lowerPrice = document.getElementById('grid-lower').value;
    const upperPrice = document.getElementById('grid-upper').value;
    const gridLevels = document.getElementById('grid-levels').value;
    const quantity = document.getElementById('grid-quantity').value;
    
    const responseContainer = document.getElementById('grid-response');
    
    try {
        const response = await fetch(`${API_BASE}/grid-setup`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                symbol, 
                lower_price: lowerPrice, 
                upper_price: upperPrice, 
                grid_levels: parseInt(gridLevels), 
                quantity_per_order: quantity 
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseContainer.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle"></i>
                    <div>
                        <strong>Success!</strong>
                        <p>Grid strategy set up successfully.</p>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                </div>
            `;
            addLogEntry(`[SUCCESS] Grid strategy set up for ${symbol}`);
        } else {
            responseContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <strong>Error!</strong>
                        <p>${data.error || 'Failed to set up grid strategy.'}</p>
                    </div>
                </div>
            `;
            addLogEntry(`[ERROR] Grid strategy setup failed: ${data.error}`);
        }
    } catch (error) {
        responseContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <div>
                    <strong>Error!</strong>
                    <p>${error.message}</p>
                </div>
            </div>
        `;
        addLogEntry(`[ERROR] Grid strategy setup failed: ${error.message}`);
    }
});

document.getElementById('grid-cancel-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const symbol = document.getElementById('cancel-grid-symbol').value;
    
    const responseContainer = document.getElementById('grid-cancel-response');
    
    try {
        const response = await fetch(`${API_BASE}/grid-cancel`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symbol })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            responseContainer.innerHTML = `
                <div class="success-message">
                    <i class="fas fa-check-circle"></i>
                    <div>
                        <strong>Success!</strong>
                        <p>All grid orders cancelled successfully.</p>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </div>
                </div>
            `;
            addLogEntry(`[SUCCESS] All grid orders cancelled for ${symbol}`);
        } else {
            responseContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-circle"></i>
                    <div>
                        <strong>Error!</strong>
                        <p>${data.error || 'Failed to cancel grid orders.'}</p>
                    </div>
                </div>
            `;
            addLogEntry(`[ERROR] Grid order cancellation failed: ${data.error}`);
        }
    } catch (error) {
        responseContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <div>
                    <strong>Error!</strong>
                    <p>${error.message}</p>
                </div>
            </div>
        `;
        addLogEntry(`[ERROR] Grid order cancellation failed: ${error.message}`);
    }
});

document.getElementById('refresh-logs').addEventListener('click', loadLogs);

document.getElementById('clearLogs').addEventListener('click', () => {
    terminalLog.innerHTML = '';
});

// Quick buy/sell buttons
document.getElementById('quickBuy').addEventListener('click', () => {
    addLogEntry("[MANUAL] Quick BUY order initiated");
    setTimeout(() => {
        addLogEntry("[SUCCESS] Quick BUY order executed");
    }, 1000);
});

document.getElementById('quickSell').addEventListener('click', () => {
    addLogEntry("[MANUAL] Quick SELL order initiated");
    setTimeout(() => {
        addLogEntry("[SUCCESS] Quick SELL order executed");
    }, 1000);
});

// Initialize the dashboard
updateActiveTab('dashboard');