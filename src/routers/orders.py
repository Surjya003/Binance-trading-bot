from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from src.database import get_db, Order
from src.market_orders import place_market_order
from src.limit_orders import place_limit_order, cancel_limit_order
from src.utils.logger import setup_logger

router = APIRouter(
    prefix="/api/orders",
    tags=["orders"]
)

logger = setup_logger('orders_router', 'api.log')

class MarketOrderRequest(BaseModel):
    symbol: str
    quantity: float
    side: str

class LimitOrderRequest(BaseModel):
    symbol: str
    quantity: float
    price: float
    side: str

class CancelOrderRequest(BaseModel):
    symbol: str
    order_id: str

@router.post("/market")
async def create_market_order(order: MarketOrderRequest, db: Session = Depends(get_db)):
    try:
        result = place_market_order(order.symbol, order.quantity, order.side)
        
        # Save to DB
        db_order = Order(
            symbol=order.symbol,
            order_id=str(result.get('orderId', 'unknown')),
            side=order.side,
            type='MARKET',
            quantity=order.quantity,
            status=result.get('status', 'FILLED')
        )
        db.add(db_order)
        db.commit()
        
        return {"message": "Market order placed", "order": result}
    except Exception as e:
        logger.error(f"Error placing market order: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/limit")
async def create_limit_order(order: LimitOrderRequest, db: Session = Depends(get_db)):
    try:
        result = place_limit_order(order.symbol, order.quantity, order.price, order.side)
        
        # Save to DB
        db_order = Order(
            symbol=order.symbol,
            order_id=str(result.get('orderId', 'unknown')),
            side=order.side,
            type='LIMIT',
            quantity=order.quantity,
            price=order.price,
            status=result.get('status', 'NEW')
        )
        db.add(db_order)
        db.commit()
        
        return {"message": "Limit order placed", "order": result}
    except Exception as e:
        logger.error(f"Error placing limit order: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cancel")
async def cancel_order(request: CancelOrderRequest, db: Session = Depends(get_db)):
    try:
        result = cancel_limit_order(request.symbol, request.order_id)
        
        # Update DB
        db_order = db.query(Order).filter(Order.order_id == request.order_id).first()
        if db_order:
            db_order.status = 'CANCELED'
            db.commit()
            
        return {"message": "Order canceled", "result": result}
    except Exception as e:
        logger.error(f"Error canceling order: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/history")
async def get_order_history(limit: int = 50, db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.timestamp.desc()).limit(limit).all()
    return orders
