"""
Stop-Limit Orders API Router
============================

This module provides API endpoints for managing stop-limit orders.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

# Import advanced stop-limit functionality
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from advanced.stop_limit import place_stop_limit_order, cancel_stop_limit_order
from utils.logger import setup_logger
from utils.errors import BinanceBotError

router = APIRouter()
logger = setup_logger('stop_limit_router', 'bot.log')

class StopLimitOrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    stop_price: float
    limit_price: float

class CancelOrderRequest(BaseModel):
    symbol: str
    order_id: int

@router.post("/place")
async def create_stop_limit_order(order: StopLimitOrderRequest):
    """
    Place a stop-limit order.
    
    Args:
        order: StopLimitOrderRequest with symbol, side, quantity, stop_price, limit_price
        
    Returns:
        dict: Order response from Binance API
    """
    try:
        logger.info(f"API request to place stop-limit order: {order.dict()}")
        
        result = place_stop_limit_order(
            symbol=order.symbol,
            quantity=order.quantity,
            stop_price=order.stop_price,
            limit_price=order.limit_price,
            side=order.side
        )
        
        logger.info(f"Stop-limit order placed successfully via API: {result}")
        return {"success": True, "data": result}
        
    except BinanceBotError as e:
        logger.error(f"Stop-limit order placement failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error placing stop-limit order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/cancel/{order_id}")
async def cancel_stop_limit(symbol: str, order_id: int):
    """
    Cancel a stop-limit order.
    
    Args:
        symbol: Trading pair symbol
        order_id: Order ID to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    try:
        logger.info(f"API request to cancel stop-limit order: {symbol} - {order_id}")
        
        result = cancel_stop_limit_order(symbol=symbol, order_id=order_id)
        
        logger.info(f"Stop-limit order cancelled successfully via API: {result}")
        return {"success": True, "data": result}
        
    except BinanceBotError as e:
        logger.error(f"Stop-limit order cancellation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error cancelling stop-limit order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/active")
async def get_active_stop_limit_orders(symbol: Optional[str] = None):
    """
    Get active stop-limit orders.
    
    Args:
        symbol: Optional trading pair symbol to filter by
        
    Returns:
        dict: List of active stop-limit orders
    """
    try:
        logger.info(f"API request to get active stop-limit orders for {symbol or 'all symbols'}")
        
        # This would typically query the database or Binance API
        # For now, return a placeholder
        return {
            "success": True,
            "data": {
                "orders": [],
                "message": "No active stop-limit orders"
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting active stop-limit orders: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
