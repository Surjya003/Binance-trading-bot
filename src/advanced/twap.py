import sys
import os
import time
import threading
import logging
from typing import Dict

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.utils.binance_client import get_binance_client
from src.utils.logger import setup_logger
from src.utils.errors import BinanceBotError
from binance.exceptions import BinanceAPIException

logger = setup_logger("twap_strategy")

# In-memory storage for executions (in a real app, use a database)
twap_executions = {}

def execute_twap(execution_id: str, symbol: str, side: str, total_quantity: float, num_orders: int, duration_minutes: float):
    """
    Executes the TWAP strategy in a background thread.
    """
    try:
        client = get_binance_client()
        quantity_per_order = total_quantity / num_orders
        interval_seconds = (duration_minutes * 60) / num_orders
        
        logger.info(f"Starting TWAP {execution_id}: {side} {total_quantity} {symbol} in {num_orders} orders over {duration_minutes} min")
        
        twap_executions[execution_id]['status'] = 'RUNNING'
        
        for i in range(num_orders):
            if twap_executions[execution_id]['status'] == 'STOPPED':
                logger.info(f"TWAP {execution_id} stopped by user")
                break
                
            # Place market order
            try:
                order = client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=round(quantity_per_order, 3) # Adjust precision
                )
                logger.info(f"TWAP {execution_id} order {i+1}/{num_orders} placed: {order['orderId']}")
                
                twap_executions[execution_id]['executed_quantity'] += quantity_per_order
                twap_executions[execution_id]['orders_placed'] += 1
                
            except Exception as e:
                logger.error(f"TWAP {execution_id} order {i+1} failed: {e}")
                # Continue to next order or retry logic
            
            if i < num_orders - 1:
                time.sleep(interval_seconds)
                
        if twap_executions[execution_id]['status'] != 'STOPPED':
            twap_executions[execution_id]['status'] = 'COMPLETED'
            logger.info(f"TWAP {execution_id} completed")
            
    except Exception as e:
        logger.error(f"TWAP {execution_id} failed: {e}")
        twap_executions[execution_id]['status'] = 'FAILED'
        twap_executions[execution_id]['error'] = str(e)

def start_twap(symbol: str, side: str, total_quantity: float, num_orders: int, duration_minutes: float):
    """
    Starts a new TWAP execution.
    """
    import uuid
    execution_id = str(uuid.uuid4())
    
    twap_executions[execution_id] = {
        'execution_id': execution_id,
        'symbol': symbol,
        'side': side,
        'total_quantity': total_quantity,
        'executed_quantity': 0.0,
        'num_orders': num_orders,
        'orders_placed': 0,
        'duration_minutes': duration_minutes,
        'status': 'PENDING',
        'start_time': datetime.now().isoformat()
    }
    
    thread = threading.Thread(
        target=execute_twap,
        args=(execution_id, symbol, side, total_quantity, num_orders, duration_minutes)
    )
    thread.daemon = True
    thread.start()
    
    return execution_id

def stop_twap(execution_id: str):
    """
    Stops a running TWAP execution.
    """
    if execution_id in twap_executions:
        twap_executions[execution_id]['status'] = 'STOPPED'
        return True
    return False

def get_twap_status(execution_id: str):
    """
    Gets the status of a TWAP execution.
    """
    return twap_executions.get(execution_id)

def get_twap_history():
    """
    Gets all TWAP executions.
    """
    return list(twap_executions.values())

from datetime import datetime

if __name__ == "__main__":
    # CLI implementation
    pass
