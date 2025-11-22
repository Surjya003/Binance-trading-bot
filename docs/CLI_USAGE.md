# CLI Usage Guide

This guide provides detailed instructions for using the Binance Bot via the command-line interface (CLI).

## Prerequisites

Ensure you have configured your `.env` file with your Binance API keys and that you are in the project root directory.

## 1. Market Orders

Execute an immediate buy or sell order at the best available market price.

**Usage:**
```bash
python src/market_orders.py <SYMBOL> <SIDE> <QUANTITY>
```

**Examples:**
```bash
# Buy 0.001 BTC
python src/market_orders.py BTCUSDT BUY 0.001

# Sell 0.001 BTC
python src/market_orders.py BTCUSDT SELL 0.001
```

## 2. Limit Orders

Place an order to buy or sell at a specific price.

**Usage:**
```bash
python src/limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE>
```

**Examples:**
```bash
# Buy 0.001 BTC at 45000 USDT
python src/limit_orders.py BTCUSDT BUY 0.001 45000

# Sell 0.001 BTC at 55000 USDT
python src/limit_orders.py BTCUSDT SELL 0.001 55000
```

## 3. Stop-Limit Orders

Place a limit order that is triggered when the price hits a stop level.

**Usage:**
```bash
python src/advanced/stop_limit.py <SYMBOL> <SIDE> <QUANTITY> <STOP_PRICE> <LIMIT_PRICE>
```

**Examples:**
```bash
# Buy 0.001 BTC when price hits 50000, with a limit of 50100
python src/advanced/stop_limit.py BTCUSDT BUY 0.001 50000 50100

# Sell 0.001 BTC when price hits 40000, with a limit of 39900
python src/advanced/stop_limit.py BTCUSDT SELL 0.001 40000 39900
```

## 4. OCO (One-Cancels-the-Other) Orders

Place a pair of orders: a Limit Maker (Take Profit) and a Stop-Limit (Stop Loss). If one executes, the other is cancelled.

**Usage:**
```bash
python src/advanced/oco.py <SYMBOL> <SIDE> <QUANTITY> <TAKE_PROFIT_PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE>
```

**Examples:**
```bash
# Buy OCO: Take Profit at 45000 (buy low), Stop Loss trigger at 55000 (buy breakout)
python src/advanced/oco.py BTCUSDT BUY 0.001 45000 55000 55100

# Sell OCO: Take Profit at 60000 (sell high), Stop Loss trigger at 40000 (stop loss)
python src/advanced/oco.py BTCUSDT SELL 0.001 60000 40000 39900
```

## 5. TWAP (Time-Weighted Average Price) Strategy

Execute a large order by splitting it into smaller chunks over a specified duration.

**Usage:**
```bash
python src/advanced/twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <NUM_ORDERS> <DURATION_MINUTES>
```

**Examples:**
```bash
# Buy 1.0 BTC over 60 minutes in 10 chunks
python src/advanced/twap.py BTCUSDT BUY 1.0 10 60
```

## 6. Grid Trading Strategy

Place a grid of buy and sell orders to profit from market volatility.

**Usage:**
```bash
python src/advanced/grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <GRID_LEVELS> <QUANTITY_PER_ORDER>
```

**Examples:**
```bash
# Grid for BTC between 40000 and 50000 with 5 levels
python src/advanced/grid_strategy.py BTCUSDT 40000 50000 5 0.001
```

## Troubleshooting

- **API Error**: Check your API keys in `.env`.
- **Timestamp Error**: Ensure your system time is synced. The bot attempts to auto-sync.
- **Insufficient Balance**: Check your USDT balance in your Futures wallet.
