"""
TWAP (Time Weighted Average Price) Orders Module
================================================

This module handles TWAP order functionality for the Binance bot.
TWAP is an algorithmic trading strategy that breaks up a large order
into smaller chunks and executes them at regular intervals.

"""

import os
import sys
import time
# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Import our custom utilities
from utils.logger import setup_logger, log_order_action, log_error
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logger = setup_logger('twap_orders', 'bot.log')

def validate_symbol(symbol):
    """
    Validate if the symbol is valid.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        
    Returns:
        bool: True if valid, False otherwise
    """
    # Basic validation - symbol should be a non-empty string
    if not symbol or not isinstance(symbol, str):
        return False
    
    # Symbol should be uppercase
    if symbol != symbol.upper():
        return False
        
    # Symbol should contain at least 3 characters
    if len(symbol) < 3:
        return False
        
    return True

def validate_quantity(quantity):
    """
    Validate if the quantity is positive.
    
    Args:
        quantity (float): Quantity to trade
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        qty = float(quantity)
        return qty > 0
    except (ValueError, TypeError):
        return False

def place_twap_order(symbol, total_quantity, interval_minutes, num_intervals, side):
    """
    Place a TWAP order on Binance.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        total_quantity (float): Total quantity to trade
        interval_minutes (int): Time interval between orders in minutes
        num_intervals (int): Number of intervals to split the order into
        side (str): 'BUY' or 'SELL'
        
    Returns:
        dict: Order response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "place_twap_order validation")
        raise error
    
    if not validate_quantity(total_quantity):
        error = InvalidQuantityError(f"Invalid total quantity: {total_quantity}")
        log_error(logger, error, "place_twap_order validation")
        raise error
        
    if not isinstance(interval_minutes, int) or interval_minutes <= 0:
        error = ValueError(f"Invalid interval minutes: {interval_minutes}")
        log_error(logger, error, "place_twap_order validation")
        raise error
        
    if not isinstance(num_intervals, int) or num_intervals <= 0:
        error = ValueError(f"Invalid number of intervals: {num_intervals}")
        log_error(logger, error, "place_twap_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "PLACE_TWAP_ORDER", symbol, total_quantity, side, 
                        price=f"interval:{interval_minutes}min,intervals:{num_intervals}")
        
        # Calculate quantity per order
        quantity_per_order = float(total_quantity) / num_intervals
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Place orders at intervals
        order_ids = []
        for i in range(num_intervals):
            try:
                # Place limit order
                order = client.futures_create_order(
                    symbol=symbol,
                    side=side.upper(),
                    type='LIMIT',
                    quantity=quantity_per_order,
                    price=get_current_market_price(client, symbol),  # Use current market price
                    timeInForce='GTC'
                )
                
                order_ids.append(order['orderId'])
                log_order_action(logger, "PLACE_TWAP_SUBORDER", symbol, quantity_per_order, side, 
                                price=order.get('price'), order_id=order['orderId'])
                
                logger.info(f"TWAP suborder {i+1}/{num_intervals} placed: {order['orderId']}")
                
                # Wait for next interval (except for the last order)
                if i < num_intervals - 1:
                    time.sleep(interval_minutes * 60)
                    
            except BinanceAPIException as e:
                custom_error = handle_binance_exception(e)
                log_error(logger, custom_error, f"place_twap_order suborder {i+1} API call")
                # Continue with remaining orders even if one fails
                continue
            except Exception as e:
                log_error(logger, e, f"place_twap_order suborder {i+1} unexpected error")
                # Continue with remaining orders even if one fails
                continue
        
        result = {
            "symbol": symbol,
            "total_quantity": total_quantity,
            "interval_minutes": interval_minutes,
            "num_intervals": num_intervals,
            "order_ids": order_ids,
            "status": "ORDER_SEQUENCE_PLACED"
        }
        
        logger.info(f"TWAP order sequence placed successfully: {len(order_ids)} orders")
        return result
        
    except Exception as e:
        log_error(logger, e, "place_twap_order unexpected error")
        raise

def get_current_market_price(client, symbol):
    """
    Get current market price for a symbol.
    
    Args:
        client (Client): Binance client instance
        symbol (str): Trading pair symbol
        
    Returns:
        str: Current market price
    """
    ticker = client.futures_symbol_ticker(symbol=symbol)
    return ticker['price']

def cancel_twap_order(symbol, order_ids):
    """
    Cancel all orders in a TWAP sequence.
    
    Args:
        symbol (str): Trading pair symbol
        order_ids (list): List of order IDs to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "cancel_twap_order validation")
        raise error
    
    if not isinstance(order_ids, list):
        error = ValueError("Order IDs must be a list")
        log_error(logger, error, "cancel_twap_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "CANCEL_TWAP_ORDER", symbol, None, None, order_id=order_ids)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Cancel all orders
        cancelled_orders = []
        failed_cancels = []
        
        for order_id in order_ids:
            try:
                result = client.futures_cancel_order(
                    symbol=symbol,
                    orderId=order_id
                )
                cancelled_orders.append(order_id)
                logger.info(f"TWAP suborder cancelled: {order_id}")
            except BinanceAPIException as e:
                log_error(logger, e, f"Failed to cancel TWAP suborder {order_id}")
                failed_cancels.append(order_id)
            except Exception as e:
                log_error(logger, e, f"Unexpected error cancelling TWAP suborder {order_id}")
                failed_cancels.append(order_id)
        
        result = {
            "symbol": symbol,
            "cancelled_orders": cancelled_orders,
            "failed_cancels": failed_cancels,
            "status": "CANCEL_OPERATION_COMPLETED"
        }
        
        logger.info(f"TWAP orders cancellation completed: {len(cancelled_orders)} cancelled, {len(failed_cancels)} failed")
        return result
        
    except Exception as e:
        log_error(logger, e, "cancel_twap_order unexpected error")
        raise

def get_twap_order_status(symbol, order_ids):
    """
    Get the status of all orders in a TWAP sequence.
    
    Args:
        symbol (str): Trading pair symbol
        order_ids (list): List of order IDs
        
    Returns:
        dict: Order status information
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "get_twap_order_status validation")
        raise error
    
    if not isinstance(order_ids, list):
        error = ValueError("Order IDs must be a list")
        log_error(logger, error, "get_twap_order_status validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "GET_TWAP_ORDER_STATUS", symbol, None, None, order_id=order_ids)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Get status for all orders
        order_statuses = []
        
        for order_id in order_ids:
            try:
                status = client.futures_get_order(
                    symbol=symbol,
                    orderId=order_id
                )
                order_statuses.append(status)
            except BinanceAPIException as e:
                log_error(logger, e, f"Failed to get status for TWAP suborder {order_id}")
                order_statuses.append({"orderId": order_id, "status": "ERROR", "error": str(e)})
            except Exception as e:
                log_error(logger, e, f"Unexpected error getting status for TWAP suborder {order_id}")
                order_statuses.append({"orderId": order_id, "status": "ERROR", "error": str(e)})
        
        result = {
            "symbol": symbol,
            "order_statuses": order_statuses,
            "status": "STATUS_RETRIEVAL_COMPLETED"
        }
        
        logger.info(f"TWAP order statuses retrieved: {len(order_statuses)} orders")
        return result
        
    except Exception as e:
        log_error(logger, e, "get_twap_order_status unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) != 6:
        print("Usage: python src/advanced/twap.py <symbol> <side> <total_quantity> <interval_minutes> <num_intervals>")
        print("Example: python src/advanced/twap.py BTCUSDT BUY 1.0 5 10")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    total_quantity = sys.argv[3]
    interval_minutes = int(sys.argv[4])
    num_intervals = int(sys.argv[5])
    
    try:
        print(f"Placing TWAP order: {side} {total_quantity} {symbol}")
        print(f"  Splitting into {num_intervals} orders every {interval_minutes} minutes")
        
        result = place_twap_order(symbol, total_quantity, interval_minutes, num_intervals, side)
        print(f"TWAP order sequence placed successfully: {len(result['order_ids'])} orders")
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error placing TWAP order: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()