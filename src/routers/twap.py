"""
TWAP (Time-Weighted Average Price) Strategy API Router
======================================================

This module provides API endpoints for managing TWAP executions.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import logging
from datetime import datetime
import sys
import os

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

# Import advanced TWAP functionality
from src.advanced.twap import start_twap, stop_twap, get_twap_status, get_twap_history as get_all_history
from src.utils.logger import setup_logger
from src.utils.errors import BinanceBotError

router = APIRouter()
logger = setup_logger('twap_router', 'bot.log')

class TWAPRequest(BaseModel):
    symbol: str
    side: str
    total_quantity: float
    num_orders: int
    duration_minutes: int

@router.post("/start")
async def start_twap_execution(request: TWAPRequest):
    """
    Start a TWAP execution.
    """
    try:
        logger.info(f"API request to start TWAP execution: {request.dict()}")
        
        execution_id = start_twap(
            symbol=request.symbol,
            side=request.side,
            total_quantity=request.total_quantity,
            num_orders=request.num_orders,
            duration_minutes=request.duration_minutes
        )
        
        return {
            "success": True,
            "data": {
                "execution_id": execution_id,
                "status": "RUNNING",
                "message": f"TWAP execution started for {request.total_quantity} {request.symbol}"
            }
        }
        
    except Exception as e:
        logger.error(f"Unexpected error starting TWAP execution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/status/{execution_id}")
async def get_execution_status(execution_id: str):
    """
    Get the status of a TWAP execution.
    """
    try:
        execution = get_twap_status(execution_id)
        
        if not execution:
            raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")
        
        # Calculate progress
        progress = (execution["executed_quantity"] / execution["total_quantity"]) * 100 if execution["total_quantity"] > 0 else 0
        execution["progress_percent"] = round(progress, 2)
        
        return {
            "success": True,
            "data": execution
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting TWAP status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/stop/{execution_id}")
async def stop_execution(execution_id: str):
    """
    Stop a running TWAP execution.
    """
    try:
        success = stop_twap(execution_id)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found or already stopped")
        
        return {
            "success": True,
            "data": {
                "execution_id": execution_id,
                "status": "STOPPED",
                "message": f"TWAP execution {execution_id} stopped successfully"
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping TWAP execution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/history")
async def get_history(limit: int = 10):
    """
    Get TWAP execution history.
    """
    try:
        executions = get_all_history()
        
        # Sort by start time (descending) and limit
        sorted_executions = sorted(executions, key=lambda x: x['start_time'], reverse=True)[:limit]
        
        # Add progress percent
        for execution in sorted_executions:
            progress = (execution["executed_quantity"] / execution["total_quantity"]) * 100 if execution["total_quantity"] > 0 else 0
            execution["progress_percent"] = round(progress, 2)
        
        return {
            "success": True,
            "data": {
                "executions": sorted_executions,
                "total": len(executions)
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting TWAP history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
