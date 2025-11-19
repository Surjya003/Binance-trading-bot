"""
OCO (One Cancels Other) Orders Module
=====================================

This module handles OCO order functionality for the Binance bot.
An OCO order combines a limit order with a stop-loss order.
When one order is executed, the other is automatically canceled.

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
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError, InvalidPriceError

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logger = setup_logger('oco_orders', 'bot.log')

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
        price (float): Price value
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        prc = float(price)
        return prc > 0
    except (ValueError, TypeError):
        return False

def place_oco_order(symbol, quantity, limit_price, stop_price, stop_limit_price, side):
    """
    Place an OCO order on Binance.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        quantity (float): Quantity to trade
        limit_price (float): Take profit price
        stop_price (float): Stop loss trigger price
        stop_limit_price (float): Stop loss limit price
        side (str): 'BUY' or 'SELL'
        
    Returns:
        dict: Order response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "place_oco_order validation")
        raise error
    
    if not validate_quantity(quantity):
        error = InvalidQuantityError(f"Invalid quantity: {quantity}")
        log_error(logger, error, "place_oco_order validation")
        raise error
        
    if not validate_price(limit_price):
        error = InvalidPriceError(f"Invalid limit price: {limit_price}")
        log_error(logger, error, "place_oco_order validation")
        raise error
        
    if not validate_price(stop_price):
        error = InvalidPriceError(f"Invalid stop price: {stop_price}")
        log_error(logger, error, "place_oco_order validation")
        raise error
        
    if not validate_price(stop_limit_price):
        error = InvalidPriceError(f"Invalid stop limit price: {stop_limit_price}")
        log_error(logger, error, "place_oco_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "PLACE_OCO_ORDER", symbol, quantity, side, 
                        price=f"limit:{limit_price},stop:{stop_price},stop_limit:{stop_limit_price}")
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Place OCO order using the correct method
        if side.upper() == 'BUY':
            # For buy orders, we're trying to enter a position
            # Stop price should be higher than limit price
            order = client.order_oco_buy(
                symbol=symbol,
                quantity=float(quantity),
                price=str(limit_price),
                stopPrice=str(stop_price),
                stopLimitPrice=str(stop_limit_price),
                stopLimitTimeInForce='GTC'
            )
        else:
            # For sell orders, we're trying to exit a position
            # Stop price should be lower than limit price
            order = client.order_oco_sell(
                symbol=symbol,
                quantity=float(quantity),
                price=str(limit_price),
                stopPrice=str(stop_price),
                stopLimitPrice=str(stop_limit_price),
                stopLimitTimeInForce='GTC'
            )
        
        logger.info(f"OCO order placed successfully: {order}")
        return order
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "place_oco_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "place_oco_order unexpected error")
        raise

def cancel_oco_order(symbol, order_list_id):
    """
    Cancel an OCO order on Binance.
    
    Args:
        symbol (str): Trading pair symbol
        order_list_id (int): Order list ID to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "cancel_oco_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "CANCEL_OCO_ORDER", symbol, None, None, order_id=order_list_id)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Cancel OCO order
        result = client.cancel_margin_oco_order(
            symbol=symbol,
            orderListId=order_list_id
        )
        
        logger.info(f"OCO order cancelled successfully: {result}")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "cancel_oco_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "cancel_oco_order unexpected error")
        raise

def get_oco_order_status(symbol, order_list_id):
    """
    Get the status of an OCO order.
    
    Args:
        symbol (str): Trading pair symbol
        order_list_id (int): Order list ID
        
    Returns:
        dict: Order status information
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "get_oco_order_status validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "GET_OCO_ORDER_STATUS", symbol, None, None, order_id=order_list_id)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Get OCO order status
        result = client.get_margin_oco_order(
            symbol=symbol,
            orderListId=order_list_id
        )
        
        logger.info(f"OCO order status retrieved: {result}")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "get_oco_order_status API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "get_oco_order_status unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) != 7:
        print("Usage: python src/advanced/oco.py <symbol> <side> <quantity> <limit_price> <stop_price> <stop_limit_price>")
        print("Example: python src/advanced/oco.py BTCUSDT SELL 0.01 50000 45000 44900")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    limit_price = sys.argv[4]
    stop_price = sys.argv[5]
    stop_limit_price = sys.argv[6]
    
    try:
        print(f"Placing OCO order: {side} {quantity} {symbol}")
        print(f"  Limit order at {limit_price}")
        print(f"  Stop order at {stop_price} with limit {stop_limit_price}")
        
        result = place_oco_order(symbol, quantity, limit_price, stop_price, stop_limit_price, side)
        print(f"OCO order placed successfully: {result}")
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error placing OCO order: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()