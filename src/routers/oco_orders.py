"""
OCO (One-Cancels-the-Other) Orders API Router
=============================================

This module provides API endpoints for managing OCO orders.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

# Import advanced OCO functionality
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from advanced.oco import place_oco_order, cancel_oco_order, get_oco_order_status
from utils.logger import setup_logger
from utils.errors import BinanceBotError

router = APIRouter()
logger = setup_logger('oco_router', 'bot.log')

class OCOOrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    limit_price: float
    stop_price: float
    stop_limit_price: float

@router.post("/place")
async def create_oco_order(order: OCOOrderRequest):
    """
    Place an OCO (One-Cancels-the-Other) order.
    
    Args:
        order: OCOOrderRequest with symbol, side, quantity, limit_price, stop_price, stop_limit_price
        
    Returns:
        dict: Order response from Binance API
    """
    try:
        logger.info(f"API request to place OCO order: {order.dict()}")
        
        result = place_oco_order(
            symbol=order.symbol,
            quantity=order.quantity,
            limit_price=order.limit_price,
            stop_price=order.stop_price,
            stop_limit_price=order.stop_limit_price,
            side=order.side
        )
        
        logger.info(f"OCO order placed successfully via API: {result}")
        return {"success": True, "data": result}
        
    except BinanceBotError as e:
        logger.error(f"OCO order placement failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error placing OCO order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.delete("/cancel/{order_list_id}")
async def cancel_oco(symbol: str, order_list_id: int):
    """
    Cancel an OCO order.
    
    Args:
        symbol: Trading pair symbol
        order_list_id: Order list ID to cancel
        
    Returns:
        dict: Cancel response from Binance API
    """
    try:
        logger.info(f"API request to cancel OCO order: {symbol} - {order_list_id}")
        
        result = cancel_oco_order(symbol=symbol, order_list_id=order_list_id)
        
        logger.info(f"OCO order cancelled successfully via API: {result}")
        return {"success": True, "data": result}
        
    except BinanceBotError as e:
        logger.error(f"OCO order cancellation failed: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error cancelling OCO order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/status/{order_list_id}")
async def get_oco_status(symbol: str, order_list_id: int):
    """
    Get the status of an OCO order.
    
    Args:
        symbol: Trading pair symbol
        order_list_id: Order list ID
        
    Returns:
        dict: Order status information
    """
    try:
        logger.info(f"API request to get OCO order status: {symbol} - {order_list_id}")
        
        result = get_oco_order_status(symbol=symbol, order_list_id=order_list_id)
        
        logger.info(f"OCO order status retrieved via API: {result}")
        return {"success": True, "data": result}
        
    except BinanceBotError as e:
        logger.error(f"Failed to get OCO order status: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error getting OCO order status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/active")
async def get_active_oco_orders(symbol: Optional[str] = None):
    """
    Get active OCO orders.
    
    Args:
        symbol: Optional trading pair symbol to filter by
        
    Returns:
        dict: List of active OCO orders
    """
    try:
        logger.info(f"API request to get active OCO orders for {symbol or 'all symbols'}")
        
        # This would typically query the database or Binance API
        # For now, return a placeholder
        return {
            "success": True,
            "data": {
                "orders": [],
                "message": "No active OCO orders"
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting active OCO orders: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
