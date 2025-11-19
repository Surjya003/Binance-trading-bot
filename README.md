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
├── .env
└── .gitignore
```

## Setup Instructions

1. Clone the repository
2. Install required dependencies: `pip install python-binance`
3. Add your Binance API keys to the `.env` file
4. Run the bot: `python src/market_orders.py`

## Security Note

Never commit your actual API keys to the repository. The `.env` file is included in `.gitignore` to prevent accidental commits.