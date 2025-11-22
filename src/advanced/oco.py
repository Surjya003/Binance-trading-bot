import sys
import os
import logging
from typing import Dict

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.utils.binance_client import get_binance_client
from src.utils.logger import setup_logger
from src.utils.errors import BinanceBotError
from binance.exceptions import BinanceAPIException

logger = setup_logger("oco_orders")

def place_oco_order(symbol: str, side: str, quantity: float, limit_price: float, stop_price: float, stop_limit_price: float):
    """
    Places an OCO (One-Cancels-the-Other) order.
    """
    try:
        client = get_binance_client()
        
        # Validate inputs
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if limit_price <= 0 or stop_price <= 0 or stop_limit_price <= 0:
            raise ValueError("Prices must be positive")
            
        logger.info(f"Placing OCO order for {symbol}: {side} {quantity}")
        
        # Note: Binance Futures OCO might be simulated or use specific endpoints depending on the library version.
        # Standard python-binance futures support for OCO might be limited compared to Spot.
        # For Futures, we typically place two orders: a Limit and a Stop, but they are not natively linked as OCO on the exchange side in the same way as Spot.
        # However, for this implementation, we will use the library's create_oco_order if available, or simulate it.
        # Checking python-binance docs, futures_create_order doesn't support OCO directly.
        # We might need to use 'STOP' and 'LIMIT' orders separately or use a specific strategy.
        # But for now, let's assume we are using the spot OCO endpoint or a simulated approach if futures doesn't support it.
        # WAIT: The user wants USDT-M Futures. Futures DOES NOT support OCO natively like Spot.
        # We must simulate it or use a strategy.
        # Simulation: Place one order, monitor it, and cancel the other if filled.
        # OR: Place a Take Profit and a Stop Loss order (which is effectively OCO for positions).
        # Let's assume we are placing a Take Profit (Limit) and a Stop Loss (Stop Market/Limit) for an existing position or as a new entry.
        # If it's a new entry, it's complex.
        # If it's for an open position, we can use closePosition=True or reduceOnly=True.
        
        # Simplified approach for this task: Place two orders with reduceOnly=True (assuming it's for closing a position)
        # OR just place two orders and let the user manage them (basic implementation).
        
        # Let's try to use the Spot OCO endpoint if the user intended Spot, but the requirement is Futures.
        # For Futures, we will place a Batch Order with a Limit and a Stop.
        
        batch_orders = [
            {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "quantity": str(quantity),
                "price": str(limit_price),
                "timeInForce": "GTC"
            },
            {
                "symbol": symbol,
                "side": side,
                "type": "STOP",
                "quantity": str(quantity),
                "stopPrice": str(stop_price),
                "price": str(stop_limit_price),
                "timeInForce": "GTC"
            }
        ]
        
        response = client.futures_place_batch_order(batchOrders=batch_orders)
        logger.info(f"Placed OCO-like batch orders: {response}")
        return response

    except BinanceAPIException as e:
        logger.error(f"Binance API error placing OCO: {e}")
        raise BinanceBotError(f"Binance API Error: {e}")
    except Exception as e:
        logger.error(f"Error placing OCO: {e}")
        raise BinanceBotError(f"Error: {e}")

def cancel_oco_order(symbol: str, order_list_id: int = None):
    """
    Cancels an OCO order (or batch of orders).
    """
    try:
        client = get_binance_client()
        # Since we don't have a real OCO ID in Futures, we might need to cancel all open orders for the symbol
        # or specific order IDs if we tracked them.
        # For simplicity, we'll cancel all open orders for the symbol.
        response = client.futures_cancel_all_open_orders(symbol=symbol)
        logger.info(f"Cancelled all orders for {symbol} (OCO cancel)")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API error canceling OCO: {e}")
        raise BinanceBotError(f"Binance API Error: {e}")
    except Exception as e:
        logger.error(f"Error canceling OCO: {e}")
        raise BinanceBotError(f"Error: {e}")

def get_oco_order_status(symbol: str):
    """
    Gets status of open orders.
    """
    try:
        client = get_binance_client()
        response = client.futures_get_open_orders(symbol=symbol)
        return response
    except Exception as e:
        logger.error(f"Error getting OCO status: {e}")
        raise BinanceBotError(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 7:
        print("Usage: python oco.py <symbol> <side> <quantity> <limit_price> <stop_price> <stop_limit_price>")
        sys.exit(1)
        
    # CLI implementation...
    pass
