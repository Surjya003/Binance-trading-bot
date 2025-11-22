import sys
import os
import time
import logging
from typing import List, Dict
from datetime import datetime

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.utils.binance_client import get_binance_client
from src.utils.logger import setup_logger
from src.utils.errors import BinanceBotError
from binance.exceptions import BinanceAPIException

logger = setup_logger("grid_strategy")

def setup_grid_orders(symbol: str, lower_price: float, upper_price: float, grid_levels: int, quantity_per_order: float):
    """
    Sets up a grid of buy and sell orders.
    """
    try:
        client = get_binance_client()
        
        # Validate inputs
        if lower_price >= upper_price:
            raise ValueError("Lower price must be less than upper price")
        if grid_levels < 2:
            raise ValueError("Grid levels must be at least 2")
            
        # Calculate grid step
        price_range = upper_price - lower_price
        step = price_range / (grid_levels - 1)
        
        current_price = float(client.futures_symbol_ticker(symbol=symbol)['price'])
        
        orders = []
        
        for i in range(grid_levels):
            price = lower_price + (i * step)
            price = round(price, 2) # Adjust precision as needed
            
            side = "BUY" if price < current_price else "SELL"
            
            # Skip if price is too close to current price (avoid immediate execution if desired, or let it fill)
            if abs(price - current_price) / current_price < 0.001:
                continue
                
            order = {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "timeInForce": "GTC",
                "quantity": quantity_per_order,
                "price": str(price)
            }
            orders.append(order)
            
        if not orders:
            logger.warning("No orders generated for grid")
            return []
            
        # Place batch orders
        logger.info(f"Placing {len(orders)} grid orders for {symbol}")
        response = client.futures_place_batch_order(batchOrders=orders)
        
        logger.info(f"Successfully placed {len(response)} grid orders")
        return response

    except BinanceAPIException as e:
        logger.error(f"Binance API error setting up grid: {e}")
        raise BinanceBotError(f"Binance API Error: {e}")
    except Exception as e:
        logger.error(f"Error setting up grid: {e}")
        raise BinanceBotError(f"Error: {e}")

def cancel_all_grid_orders(symbol: str):
    """
    Cancels all open orders for a symbol (stopping the grid).
    """
    try:
        client = get_binance_client()
        response = client.futures_cancel_all_open_orders(symbol=symbol)
        logger.info(f"Cancelled all orders for {symbol}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API error canceling grid: {e}")
        raise BinanceBotError(f"Binance API Error: {e}")
    except Exception as e:
        logger.error(f"Error canceling grid: {e}")
        raise BinanceBotError(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 6:
        print("Usage: python grid_strategy.py <symbol> <lower_price> <upper_price> <grid_levels> <quantity_per_order>")
        sys.exit(1)

    symbol = sys.argv[1]
    lower_price = float(sys.argv[2])
    upper_price = float(sys.argv[3])
    grid_levels = int(sys.argv[4])
    quantity_per_order = float(sys.argv[5])

    try:
        setup_grid_orders(symbol, lower_price, upper_price, grid_levels, quantity_per_order)
        print(f"Grid strategy setup complete for {symbol}")
    except Exception as e:
        print(f"Error: {e}")
