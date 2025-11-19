# surjy Binance Bot

This is a Binance trading bot implementation with market orders, limit orders, and advanced order types.

## Directory Structure

```
surjy_binance_bot/
├── src/
│   ├── market_orders.py
│   ├── limit_orders.py
│   └── advanced/
│       ├── oco.py
│       └── twap.py
├── bot.log
├── report.pdf
├── requirements.txt
├── .env
└── .gitignore
```

## Setup Instructions

1. Clone the repository
2. Install required dependencies: `pip install -r requirements.txt`
3. Add your Binance API keys to the `.env` file
4. Run the bot:
   - Market orders: `python src/market_orders.py BTCUSDT BUY 0.01`
   - Limit orders: `python src/limit_orders.py BTCUSDT BUY 0.01 50000`

## Security Note

Never commit your actual API keys to the repository. The `.env` file is included in `.gitignore` to prevent accidental commits.