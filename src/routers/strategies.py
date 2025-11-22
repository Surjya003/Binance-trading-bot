from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.advanced.grid_strategy import setup_grid_orders, cancel_all_grid_orders
from src.utils.logger import setup_logger

router = APIRouter(
    prefix="/api/strategies",
    tags=["strategies"]
)

logger = setup_logger('strategies_router', 'api.log')

class GridSetupRequest(BaseModel):
    symbol: str
    lower_price: float
    upper_price: float
    grid_levels: int
    quantity_per_order: float

class GridCancelRequest(BaseModel):
    symbol: str

@router.post("/grid/setup")
async def setup_grid(request: GridSetupRequest):
    try:
        result = setup_grid_orders(
            request.symbol,
            request.lower_price,
            request.upper_price,
            request.grid_levels,
            request.quantity_per_order
        )
        return {"message": "Grid orders set up", "result": result}
    except Exception as e:
        logger.error(f"Error setting up grid: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/grid/cancel")
async def cancel_grid(request: GridCancelRequest):
    try:
        result = cancel_all_grid_orders(request.symbol)
        return {"message": "Grid orders canceled", "result": result}
    except Exception as e:
        logger.error(f"Error canceling grid: {e}")
        raise HTTPException(status_code=400, detail=str(e))
