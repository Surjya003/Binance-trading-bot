"""
Stop-Limit Orders Module
=======================

This module handles stop-limit order functionality for the Binance bot.
A stop-limit order is a conditional trade that combines the features of a stop order
with those of a limit order. It is placed at a stop price and will be executed as 
a limit order at a specified price once the stop price is reached.

"""

import os
import sys
# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Import our custom utilities
from utils.logger import setup_logger, log_order_action, log_error
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError, InvalidPriceError, BinanceBotError
from utils.binance_client import get_binance_client

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Validate API keys are present
if not api_key or not api_secret:
    raise ValueError("Binance API keys not found in environment variables. Please check your .env file.")

# Configure logging
logger = setup_logger('stop_limit_orders', 'bot.log')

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
    # Check if quantity is None or empty string
    if quantity is None or quantity == '':
        return False
    
    try:
        qty = float(quantity)
        return qty > 0
    except (ValueError, TypeError):
        return False

def validate_price(price):
    """
    Validate if the price is positive.
    
    Args:
        price (float): Price value
        
    Returns:
        bool: True if valid, False otherwise
    """
    # Check if price is None or empty string
    if price is None or price == '':
        return False
    
    try:
        prc = float(price)
        return prc > 0
    except (ValueError, TypeError):
        return False

def validate_side(side):
    """
    Validate if the side is valid.
    
    Args:
        side (str): 'BUY' or 'SELL'
        
    Returns:
        bool: True if valid, False otherwise
    """
    return side.upper() in ['BUY', 'SELL']

def place_stop_limit_order(symbol, quantity, stop_price, limit_price, side):
    """
    Place a stop-limit order on Binance.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        quantity (float): Quantity to trade
        stop_price (float): Stop price (trigger price)
        limit_price (float): Limit price (execution price)
        side (str): 'BUY' or 'SELL'
        
    Returns:
        dict: Order response from Binance API
    """
        
    if not validate_price(limit_price):
        error = InvalidPriceError(f"Invalid limit price: {limit_price}")
        log_error(logger, error, "place_stop_limit_order validation")
        raise error
        
    if not validate_side(side):
        error = ValueError(f"Invalid side: {side}")
        log_error(logger, error, "place_stop_limit_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "PLACE_STOP_LIMIT_ORDER", symbol, quantity, side, 
                        price=f"stop:{stop_price},limit:{limit_price}")
        
        # Get Binance client with timestamp synchronization
        client = get_binance_client()
        
        # Test API connection first
        try:
            client.get_account()
        except BinanceAPIException as e:
            if e.code == -2015:  # Invalid API key
                raise BinanceBotError("Invalid API key, secret, or permissions. Please check your .env file and Binance API settings.")
            else:
                raise
        
        # Place stop-limit order
        if side.upper() == 'BUY':
            order = client.futures_create_order(
                symbol=symbol,
                side=side.upper(),
                type='STOP',
                quantity=float(quantity),
                stopPrice=str(stop_price),
                price=str(limit_price),
                timeInForce='GTC'  # Good Til Cancelled
            )
        else:
            order = client.futures_create_order(
                symbol=symbol,
                side=side.upper(),
                type='STOP',
                quantity=float(quantity),
                stopPrice=str(stop_price),
                price=str(limit_price),
                timeInForce='GTC'  # Good Til Cancelled
            )
        
        logger.info(f"Stop-limit order placed successfully: {order}")
        return order
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "place_stop_limit_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "place_stop_limit_order unexpected error")
        raise

def cancel_stop_limit_order(symbol, order_id):
    """
    Cancel a stop-limit order on Binance.
    
    Args:
        symbol (str): Trading pair symbol
        order_id (int): Order ID to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "cancel_stop_limit_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "CANCEL_STOP_LIMIT_ORDER", symbol, None, None, order_id=order_id)
        
        # Get Binance client with timestamp synchronization
        client = get_binance_client()
        
        # Test API connection first
        try:
            client.get_account()
        except BinanceAPIException as e:
            if e.code == -2015:  # Invalid API key
                raise BinanceBotError("Invalid API key, secret, or permissions. Please check your .env file and Binance API settings.")
            else:
                raise
        
        # Cancel order
        result = client.futures_cancel_order(
            symbol=symbol,
            orderId=order_id
        )
        
        logger.info(f"Stop-limit order cancelled successfully: {result}")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "cancel_stop_limit_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "cancel_stop_limit_order unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) != 6:
        print("Usage: python src/advanced/stop_limit.py <symbol> <side> <quantity> <stop_price> <limit_price>")
        print("Example: python src/advanced/stop_limit.py BTCUSDT BUY 0.01 50000 49900")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    stop_price = sys.argv[4]
    limit_price = sys.argv[5]
    
    try:
        print(f"Placing stop-limit order: {side} {quantity} {symbol} at stop {stop_price} and limit {limit_price}")
        result = place_stop_limit_order(symbol, quantity, stop_price, limit_price, side)
        print(f"Order placed successfully: {result}")
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error placing order: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()