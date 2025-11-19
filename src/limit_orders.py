"""
Limit Orders Module
===================

This module handles limit order functionality for the Binance bot.
Limit orders are placed at a specific price and will only execute when that price is reached.

"""

import os
import sys
import logging
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Import our custom utilities
from utils.logger import setup_logger, log_order_action, log_error
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError, InvalidPriceError, InvalidSideError

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logger = setup_logger('limit_orders', 'bot.log')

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

def validate_price(price):
    """
    Validate if the price is positive.
    
    Args:
        price (float): Limit price
        
    Returns:
        bool: True if valid, False otherwise
    """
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

def place_limit_order(symbol, quantity, price, side):
    """
    Place a limit order on Binance.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        quantity (float): Quantity to trade
        price (float): Limit price
        side (str): 'BUY' or 'SELL'
        
    Returns:
        dict: Order response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "place_limit_order validation")
        raise error
    
    if not validate_quantity(quantity):
        error = InvalidQuantityError(f"Invalid quantity: {quantity}")
        log_error(logger, error, "place_limit_order validation")
        raise error
        
    if not validate_price(price):
        error = InvalidPriceError(f"Invalid price: {price}")
        log_error(logger, error, "place_limit_order validation")
        raise error
        
    if not validate_side(side):
        error = InvalidSideError(f"Invalid side: {side}")
        log_error(logger, error, "place_limit_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "PLACE_LIMIT_ORDER", symbol, quantity, side, price=price)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Place limit order
        order = client.futures_create_order(
            symbol=symbol,
            side=side.upper(),
            type='LIMIT',
            quantity=float(quantity),
            price=str(price),
            timeInForce='GTC'  # Good Til Cancelled
        )
        
        logger.info(f"Limit order placed successfully: {order}")
        return order
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "place_limit_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "place_limit_order unexpected error")
        raise

def cancel_limit_order(symbol, order_id):
    """
    Cancel a limit order on Binance.
    
    Args:
        symbol (str): Trading pair symbol
        order_id (int): Order ID to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "cancel_limit_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "CANCEL_LIMIT_ORDER", symbol, None, None, order_id=order_id)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Cancel order
        result = client.futures_cancel_order(
            symbol=symbol,
            orderId=order_id
        )
        
        logger.info(f"Limit order cancelled successfully: {result}")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "cancel_limit_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "cancel_limit_order unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) != 5:
        print("Usage: python src/limit_orders.py <symbol> <side> <quantity> <price>")
        print("Example: python src/limit_orders.py BTCUSDT BUY 0.01 50000")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    price = sys.argv[4]
    
    try:
        print(f"Placing limit order: {side} {quantity} {symbol} at {price}")
        result = place_limit_order(symbol, quantity, price, side)
        print(f"Order placed successfully: {result}")
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error placing order: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()