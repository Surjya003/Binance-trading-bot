"""
Market Orders Module
====================

This module handles market order functionality for the Binance bot.
Market orders are executed immediately at the current market price.

"""

import os
import sys
import logging
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Import our custom utilities
from utils.logger import setup_logger, log_order_action, log_error
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError, InvalidSideError

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logger = setup_logger('market_orders', 'bot.log')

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

def validate_side(side):
    """
    Validate if the side is valid.
    
    Args:
        side (str): 'BUY' or 'SELL'
        
    Returns:
        bool: True if valid, False otherwise
    """
    return side.upper() in ['BUY', 'SELL']

def place_market_order(symbol, quantity, side):
    """
    Place a market order on Binance.
    
    Args:
        symbol (str): Trading pair symbol (e.g., 'BTCUSDT')
        quantity (float): Quantity to trade
        side (str): 'BUY' or 'SELL'
        
    Returns:
        dict: Order response from Binance API
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "place_market_order validation")
        raise error
    
    if not validate_quantity(quantity):
        error = InvalidQuantityError(f"Invalid quantity: {quantity}")
        log_error(logger, error, "place_market_order validation")
        raise error
        
    if not validate_side(side):
        error = InvalidSideError(f"Invalid side: {side}")
        log_error(logger, error, "place_market_order validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "PLACE_MARKET_ORDER", symbol, quantity, side)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Place market order
        order = client.futures_create_order(
            symbol=symbol,
            side=side.upper(),
            type='MARKET',
            quantity=float(quantity)
        )
        
        logger.info(f"Market order placed successfully: {order}")
        return order
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "place_market_order API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "place_market_order unexpected error")
        raise

def get_market_price(symbol):
    """
    Get the current market price for a symbol.
    
    Args:
        symbol (str): Trading pair symbol
        
    Returns:
        float: Current market price
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "get_market_price validation")
        raise error
    
    try:
        # Log the action
        logger.info(f"Getting market price for {symbol}")
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Get ticker price
        ticker = client.futures_symbol_ticker(symbol=symbol)
        price = float(ticker['price'])
        
        logger.info(f"Market price for {symbol}: {price}")
        return price
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "get_market_price API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "get_market_price unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) != 4:
        print("Usage: python src/market_orders.py <symbol> <side> <quantity>")
        print("Example: python src/market_orders.py BTCUSDT BUY 0.01")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = sys.argv[3]
    
    try:
        print(f"Placing market order: {side} {quantity} {symbol}")
        result = place_market_order(symbol, quantity, side)
        print(f"Order placed successfully: {result}")
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error placing order: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()