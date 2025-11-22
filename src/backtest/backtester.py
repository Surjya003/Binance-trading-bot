import pandas as pd
from binance.client import Client
from .engine import BacktestEngine
from datetime import datetime
import os
from dotenv import load_dotenv

class Backtester:
    def __init__(self, symbol, start_date, end_date, interval='1h', initial_balance=10000.0):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.interval = interval
        self.initial_balance = initial_balance
        self.engine = BacktestEngine(initial_balance_usdt=initial_balance)
        
        load_dotenv()
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        self.client = Client(api_key, api_secret)

    def fetch_data(self):
        print(f"Fetching historical data for {self.symbol} from {self.start_date} to {self.end_date}...")
        klines = self.client.get_historical_klines(
            self.symbol, 
            self.interval, 
            self.start_date, 
            self.end_date
        )
        
        data = []
        for k in klines:
            data.append({
                'time': datetime.fromtimestamp(k[0]/1000),
                'open': float(k[1]),
                'high': float(k[2]),
                'low': float(k[3]),
                'close': float(k[4]),
                'volume': float(k[5])
            })
        return data

    def run_grid_strategy(self, lower_price, upper_price, grid_levels, quantity_per_order):
        data = self.fetch_data()
        print(f"Starting backtest with {len(data)} candles...")
        
        # Simple Grid Logic Setup
        grid_step = (upper_price - lower_price) / grid_levels
        buy_orders = []
        sell_orders = []
        
        # Initial placement (simplified for backtest)
        for i in range(grid_levels):
            price = lower_price + (i * grid_step)
            # Place buy orders below current price, sell above
            # For backtest start, we'll just place them all as limits if we had the balance
            # But to keep it simple, we'll just place buys for now
            self.engine.place_order({
                'symbol': self.symbol,
                'side': 'BUY',
                'type': 'LIMIT',
                'quantity': quantity_per_order,
                'price': price
            })

        for candle in data:
            self.engine.process_candle(candle)
            
            # Re-grid logic (simplified)
            # If a buy filled, place a sell above
            # If a sell filled, place a buy below
            # This requires checking the engine's trade history or filled orders
            # For this MVP backtester, we'll rely on the engine's passive execution
            
        final_value = self.engine.get_portfolio_value()
        roi = ((final_value - self.initial_balance) / self.initial_balance) * 100
        
        return {
            "initial_balance": self.initial_balance,
            "final_balance": final_value,
            "roi": roi,
            "trades": len(self.engine.trade_history)
        }
