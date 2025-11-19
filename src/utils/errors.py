"""
Error Handling Module
====================

This module provides error handling functionality for the Binance bot.
It defines custom exceptions and error handling utilities.

"""

from binance.exceptions import BinanceAPIException

class BinanceBotError(Exception):
    """Base exception class for Binance bot errors."""
    pass

class InvalidSymbolError(BinanceBotError):
    """Raised when an invalid symbol is provided."""
    pass

class InvalidQuantityError(BinanceBotError):
    """Raised when an invalid quantity is provided."""
    pass

class InvalidPriceError(BinanceBotError):
    """Raised when an invalid price is provided."""
    pass

class InvalidSideError(BinanceBotError):
    """Raised when an invalid side is provided."""
    pass

class InsufficientMarginError(BinanceBotError):
    """Raised when there is insufficient margin for an order."""
    pass

class OrderNotFoundError(BinanceBotError):
    """Raised when an order is not found."""
    pass

def handle_binance_exception(e):
    """
    Handle specific Binance API exceptions.
    
    Args:
        e (BinanceAPIException): Binance API exception
        
    Returns:
        BinanceBotError: Custom exception based on the API error
    """
    error_code = getattr(e, 'code', None)
    error_message = getattr(e, 'message', str(e))
    
    # Handle specific error codes
    if error_code == -2019:
        return InsufficientMarginError("Insufficient margin for order")
    elif error_code == -1121:
        return InvalidSymbolError(f"Invalid symbol: {error_message}")
    elif error_code == -1111:
        return InvalidQuantityError(f"Invalid quantity: {error_message}")
    elif error_code == -1112:
        return InvalidPriceError(f"Invalid price: {error_message}")
    elif error_code == -2011:
        return OrderNotFoundError(f"Order not found: {error_message}")
    else:
        # Return generic error for unhandled cases
        return BinanceBotError(f"Binance API error: {error_message}")

def format_error_message(error):
    """
    Format error message for display.
    
    Args:
        error (Exception): Exception object
        
    Returns:
        str: Formatted error message
    """
    if isinstance(error, BinanceAPIException):
        return f"Binance API Error: {getattr(error, 'message', str(error))} (Code: {getattr(error, 'code', 'N/A')})"
    elif isinstance(error, BinanceBotError):
        return f"Binance Bot Error: {str(error)}"
    else:
        return f"Unexpected Error: {str(error)}"