"""
Grid Trading Strategy Module
===========================

This module implements a grid trading strategy for the Binance bot.
Grid trading involves placing buy orders at lower prices and sell orders at higher prices
within a specified price range, profiting from market volatility.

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
from utils.errors import handle_binance_exception, format_error_message, InvalidSymbolError, InvalidQuantityError, InvalidPriceError

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logger = setup_logger('grid_strategy', 'bot.log')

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

def validate_price_range(lower_price, upper_price):
    """
    Validate if the price range is valid.
    
    Args:
        lower_price (float): Lower price boundary
        upper_price (float): Upper price boundary
        
    Returns:
        bool: True if valid, False otherwise
    """
    try:
        lower = float(lower_price)
        upper = float(upper_price)
        return upper > lower > 0
    except (ValueError, TypeError):
        return False

def setup_grid_orders(symbol, lower_price, upper_price, grid_levels, quantity_per_order):
    """
    Set up grid orders within a price range.
    
    Args:
        symbol (str): Trading pair symbol
        lower_price (float): Lower price boundary
        upper_price (float): Upper price boundary
        grid_levels (int): Number of grid levels
        quantity_per_order (float): Quantity for each order
        
    Returns:
        dict: Dictionary containing buy and sell orders
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "setup_grid_orders validation")
        raise error
    
    if not validate_price_range(lower_price, upper_price):
        error = InvalidPriceError(f"Invalid price range: {lower_price} - {upper_price}")
        log_error(logger, error, "setup_grid_orders validation")
        raise error
        
    if not isinstance(grid_levels, int) or grid_levels <= 0:
        error = ValueError(f"Invalid grid levels: {grid_levels}")
        log_error(logger, error, "setup_grid_orders validation")
        raise error
        
    if not validate_quantity(quantity_per_order):
        error = InvalidQuantityError(f"Invalid quantity per order: {quantity_per_order}")
        log_error(logger, error, "setup_grid_orders validation")
        raise error
    
    try:
        # Log the action
        logger.info(f"Setting up grid orders for {symbol} between {lower_price} and {upper_price} with {grid_levels} levels")
        
        # Calculate price step
        price_step = (float(upper_price) - float(lower_price)) / (grid_levels - 1)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Get current price to determine initial order sides
        ticker = client.futures_symbol_ticker(symbol=symbol)
        current_price = float(ticker['price'])
        
        # Create grid orders
        buy_orders = []
        sell_orders = []
        
        for i in range(grid_levels):
            price = float(lower_price) + (i * price_step)
            
            if price < current_price:
                # Place buy order below current price
                order = client.futures_create_order(
                    symbol=symbol,
                    side='BUY',
                    type='LIMIT',
                    quantity=float(quantity_per_order),
                    price=str(round(price, 2)),
                    timeInForce='GTC'
                )
                buy_orders.append(order)
                log_order_action(logger, "PLACE_GRID_BUY_ORDER", symbol, quantity_per_order, 'BUY', price=round(price, 2))
                
            elif price > current_price:
                # Place sell order above current price
                order = client.futures_create_order(
                    symbol=symbol,
                    side='SELL',
                    type='LIMIT',
                    quantity=float(quantity_per_order),
                    price=str(round(price, 2)),
                    timeInForce='GTC'
                )
                sell_orders.append(order)
                log_order_action(logger, "PLACE_GRID_SELL_ORDER", symbol, quantity_per_order, 'SELL', price=round(price, 2))
        
        result = {
            'buy_orders': buy_orders,
            'sell_orders': sell_orders,
            'total_orders': len(buy_orders) + len(sell_orders)
        }
        
        logger.info(f"Grid orders set up successfully: {result['total_orders']} orders placed")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "setup_grid_orders API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "setup_grid_orders unexpected error")
        raise

def cancel_all_grid_orders(symbol):
    """
    Cancel all open grid orders for a symbol.
    
    Args:
        symbol (str): Trading pair symbol
        
    Returns:
        dict: Cancel response
    """
    # Validate inputs
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "cancel_all_grid_orders validation")
        raise error
    
    try:
        # Log the action
        log_order_action(logger, "CANCEL_ALL_GRID_ORDERS", symbol, None, None)
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Cancel all open orders for the symbol
        result = client.futures_cancel_all_open_orders(symbol=symbol)
        
        logger.info(f"All grid orders cancelled for {symbol}: {result}")
        return result
        
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "cancel_all_grid_orders API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "cancel_all_grid_orders unexpected error")
        raise

def monitor_grid_orders(symbol, check_interval=60):
    """
    Monitor grid orders and replace filled orders.
    
    Args:
        symbol (str): Trading pair symbol
        check_interval (int): Time interval between checks in seconds
    """
    if not validate_symbol(symbol):
        error = InvalidSymbolError(f"Invalid symbol: {symbol}")
        log_error(logger, error, "monitor_grid_orders validation")
        raise error
    
    try:
        logger.info(f"Starting grid order monitoring for {symbol}")
        
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        while True:
            # Check order status
            orders = client.futures_get_open_orders(symbol=symbol)
            
            # Process filled orders and replace them
            # This is a simplified implementation - in a real system, you would
            # implement more sophisticated logic to replace filled orders
            
            logger.info(f"Checked {len(orders)} open orders for {symbol}")
            
            # Wait before next check
            time.sleep(check_interval)
            
    except BinanceAPIException as e:
        custom_error = handle_binance_exception(e)
        log_error(logger, custom_error, "monitor_grid_orders API call")
        raise custom_error
    except Exception as e:
        log_error(logger, e, "monitor_grid_orders unexpected error")
        raise

def main():
    """Main function to handle CLI usage."""
    if len(sys.argv) < 6 or len(sys.argv) > 7:
        print("Usage: python src/advanced/grid_strategy.py <symbol> <lower_price> <upper_price> <grid_levels> <quantity_per_order> [monitor]")
        print("Example: python src/advanced/grid_strategy.py BTCUSDT 45000 55000 5 0.01")
        print("To monitor: python src/advanced/grid_strategy.py BTCUSDT 45000 55000 5 0.01 monitor")
        sys.exit(1)
    
    symbol = sys.argv[1]
    lower_price = sys.argv[2]
    upper_price = sys.argv[3]
    grid_levels = int(sys.argv[4])
    quantity_per_order = sys.argv[5]
    monitor = len(sys.argv) > 6 and sys.argv[6].lower() == 'monitor'
    
    try:
        print(f"Setting up grid orders for {symbol} between {lower_price} and {upper_price}")
        result = setup_grid_orders(symbol, lower_price, upper_price, grid_levels, quantity_per_order)
        print(f"Grid orders set up successfully: {result['total_orders']} orders placed")
        
        if monitor:
            print("Starting grid order monitoring...")
            monitor_grid_orders(symbol)
            
    except Exception as e:
        error_msg = format_error_message(e)
        print(f"Error setting up grid orders: {error_msg}")
        logger.error(f"CLI error: {error_msg}")
        sys.exit(1)

if __name__ == "__main__":
    main()