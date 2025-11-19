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

# Load environment variables
load_dotenv()

# Get API keys from environment variables
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

# Configure logging
logging.basicConfig(filename='bot.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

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
        raise ValueError(f"Invalid symbol: {symbol}")
    
    if not validate_quantity(quantity):
        raise ValueError(f"Invalid quantity: {quantity}")
        
    if not validate_price(price):
        raise ValueError(f"Invalid price: {price}")
        
    if not validate_side(side):
        raise ValueError(f"Invalid side: {side}")
    
    try:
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
        
        logging.info(f"Limit order placed: {order}")
        return order
        
    except BinanceAPIException as e:
        logging.error(f"Binance API error: {e}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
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
        raise ValueError(f"Invalid symbol: {symbol}")
    
    try:
        # Initialize Binance client
        client = Client(api_key, api_secret)
        
        # Cancel order
        result = client.futures_cancel_order(
            symbol=symbol,
            orderId=order_id
        )
        
        logging.info(f"Limit order cancelled: {result}")
        return result
        
    except BinanceAPIException as e:
        logging.error(f"Binance API error: {e}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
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
        print(f"Error placing order: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()