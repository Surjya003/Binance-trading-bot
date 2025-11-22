# Binance USDT-M Futures Trading Bot

A professional-grade trading bot for Binance USDT-M Futures, featuring a modern React/Vite frontend, FastAPI backend, and advanced trading strategies.

![Binance Bot](https://img.shields.io/badge/Binance-Bot-F0B90B?style=for-the-badge&logo=binance&logoColor=black)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)

## 🚀 Features

### Core Trading
- **Market Orders**: Instant execution at best available price
- **Limit Orders**: Buy/Sell at specific price points
- **Stop-Limit Orders**: Trigger limit orders when price hits a stop level
- **OCO (One-Cancels-the-Other)**: Combine Take Profit and Stop Loss orders

### Algorithmic Strategies
- **TWAP (Time-Weighted Average Price)**: Execute large orders over time to minimize slippage
- **Grid Trading**: Profit from market volatility with automated buy/sell grids

### Technical Features
- **Real-time Dashboard**: Live balance, PnL, and active orders
- **Timestamp Synchronization**: Automatic time offset calculation to prevent API errors
- **Structured Logging**: Detailed logs for debugging and audit
- **Database Persistence**: SQLite database for order history and settings
- **WebSocket Integration**: Real-time updates (in progress)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd surjy_binance_bot
   ```

2. **Install Backend Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Frontend Dependencies**
   ```bash
   cd frontend
   npm install
   ```

4. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_api_secret_here
   BINANCE_TESTNET=True  # Set to False for real trading
   ```

## 🏃‍♂️ Usage

### Starting the Application

1. **Run the Backend & Frontend (Combined)**
   ```bash
   python src/main.py
   ```
   Access the web interface at `http://localhost:8000`

### CLI Usage

You can also use the bot via command line:

```bash
# Market Order
python src/market_orders.py BTCUSDT BUY 0.001

# Limit Order
python src/limit_orders.py BTCUSDT BUY 0.001 50000

# Stop-Limit Order
python src/advanced/stop_limit.py BTCUSDT BUY 0.001 50000 49900

# OCO Order
python src/advanced/oco.py BTCUSDT BUY 0.001 55000 45000 44900

# TWAP Strategy
python src/advanced/twap.py BTCUSDT BUY 1.0 10 60

# Grid Strategy
python src/advanced/grid_strategy.py BTCUSDT 40000 50000 5 0.001
```

See [CLI Usage Guide](docs/CLI_USAGE.md) for more details.

## 📚 Documentation

- [CLI Usage Guide](docs/CLI_USAGE.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Testing Report](TESTING_REPORT.md)

## ⚠️ Disclaimer

This software is for educational purposes only. Do not risk money you cannot afford to lose. The authors are not responsible for any financial losses incurred while using this bot.

## 📄 License

MIT License