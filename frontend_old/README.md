# Binance Trading Bot Frontend

This is the frontend interface for the Binance trading bot, which connects to the Python backend via a REST API.

## Features

- Dashboard with real-time price data
- Market order execution
- Limit order placement and cancellation
- Grid trading strategy setup
- Real-time logs monitoring
- Responsive design for all devices

## Setup Instructions

1. **Install Dependencies**:
   Make sure you have all required Python packages installed:
   ```
   pip install -r requirements.txt
   ```

2. **Start the Backend API**:
   Run the Flask API server:
   ```
   python api.py
   ```
   The API will start on `http://localhost:5000`

3. **Open the Frontend**:
   Open `frontend/index.html` in your web browser.

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/market-price/<symbol>` - Get current market price
- `POST /api/market-order` - Place market order
- `POST /api/limit-order` - Place limit order
- `POST /api/cancel-order` - Cancel order
- `POST /api/grid-setup` - Set up grid strategy
- `POST /api/grid-cancel` - Cancel all grid orders
- `GET /api/logs` - Get recent logs

## Usage

1. **Dashboard**: View real-time market data and bot status
2. **Market Orders**: Execute immediate trades at market price
3. **Limit Orders**: Place orders at specific prices
4. **Grid Strategy**: Set up automated grid trading
5. **Logs**: Monitor bot activity and errors

## Security Note

The API uses CORS to allow connections from the frontend. In a production environment, you should configure CORS to only allow specific origins.