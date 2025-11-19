"""
Structured Logger Module
========================

This module provides structured logging functionality for the Binance bot.
It configures logging with timestamps, log levels, and error traces.

"""

import logging
import os
import sys
from datetime import datetime

def setup_logger(name, log_file='bot.log', level=logging.INFO):
    """
    Set up a structured logger with file and console handlers.
    
    Args:
        name (str): Name of the logger
        log_file (str): Path to the log file
        level (int): Logging level
        
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Prevent adding multiple handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Create formatter with timestamp and error traces
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def log_order_action(logger, action, symbol, quantity, side, price=None, order_id=None):
    """
    Log order-related actions with structured format.
    
    Args:
        logger (logging.Logger): Logger instance
        action (str): Action type (e.g., 'PLACE_ORDER', 'CANCEL_ORDER')
        symbol (str): Trading pair symbol
        quantity (float): Order quantity
        side (str): Order side ('BUY' or 'SELL')
        price (float, optional): Order price for limit orders
        order_id (int, optional): Order ID
    """
    log_data = {
        'action': action,
        'symbol': symbol,
        'quantity': quantity,
        'side': side,
        'price': price,
        'order_id': order_id
    }
    
    logger.info(f"Order action: {log_data}")

def log_error(logger, error, context=None):
    """
    Log errors with full traceback information.
    
    Args:
        logger (logging.Logger): Logger instance
        error (Exception): Exception object
        context (str, optional): Additional context information
    """
    import traceback
    
    error_info = {
        'error_type': type(error).__name__,
        'error_message': str(error),
        'traceback': traceback.format_exc(),
        'context': context
    }
    
    logger.error(f"Error occurred: {error_info}")

# Create a default logger instance
default_logger = setup_logger('binance_bot')