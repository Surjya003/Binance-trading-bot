from fastapi import APIRouter, HTTPException
from binance.exceptions import BinanceAPIException
import os
from dotenv import load_dotenv
from src.utils.logger import setup_logger
from src.utils.binance_client import get_binance_client

router = APIRouter(
    prefix="/api/wallet",
    tags=["wallet"]
)

logger = setup_logger('wallet_router', 'api.log')

load_dotenv()
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

@router.get("/balance")
async def get_balance():
    try:
        if not api_key or not api_secret:
            # Return mock data if no keys
            return {
                "total_balance_usdt": 10000.00,
                "balances": [
                    {"asset": "BTC", "free": "0.1", "locked": "0.0"},
                    {"asset": "USDT", "free": "5000.0", "locked": "0.0"}
                ]
            }

        client = get_binance_client()
        account = client.get_account()
        
        # Get non-zero balances
        balances = [b for b in account['balances'] if float(b['free']) > 0 or float(b['locked']) > 0]
        
        # Calculate total balance in USDT
        total_usdt = 0.0
        enriched_balances = []
        
        for balance in balances:
            asset = balance['asset']
            free = float(balance['free'])
            locked = float(balance['locked'])
            total = free + locked
            
            # Get USDT value
            usdt_value = 0.0
            if asset == 'USDT':
                usdt_value = total
            else:
                try:
                    # Try to get price in USDT
                    ticker = client.get_symbol_ticker(symbol=f"{asset}USDT")
                    price = float(ticker['price'])
                    usdt_value = total * price
                except:
                    # If pair doesn't exist, try with BTC or skip
                    try:
                        ticker_btc = client.get_symbol_ticker(symbol=f"{asset}BTC")
                        btc_price = float(ticker_btc['price'])
                        btc_usdt = client.get_symbol_ticker(symbol="BTCUSDT")
                        usdt_value = total * btc_price * float(btc_usdt['price'])
                    except:
                        usdt_value = 0.0
            
            total_usdt += usdt_value
            
            enriched_balances.append({
                "asset": asset,
                "free": balance['free'],
                "locked": balance['locked'],
                "total": str(total),
                "usdt_value": round(usdt_value, 2)
            })
        
        return {
            "total_balance_usdt": round(total_usdt, 2),
            "balances": enriched_balances
        }
    except BinanceAPIException as e:
        logger.error(f"Binance API error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics")
async def get_account_statistics():
    """Get account statistics including 24h change"""
    try:
        if not api_key or not api_secret:
            # Return mock data
            return {
                "total_balance_usdt": 10000.00,
                "change_24h_percent": 2.5,
                "change_24h_usdt": 250.00,
                "active_orders": 0,
                "total_trades_24h": 0
            }
        
        client = get_binance_client()
        
        # Get current balance
        balance_data = await get_balance()
        total_balance = balance_data.get('total_balance_usdt', 0)
        
        # For 24h change, we would need historical data
        # For now, return placeholder values
        # In production, you'd store daily snapshots in the database
        
        return {
            "total_balance_usdt": total_balance,
            "change_24h_percent": 0.0,  # Placeholder
            "change_24h_usdt": 0.0,  # Placeholder
            "active_orders": 0,  # Would query from database
            "total_trades_24h": 0  # Would query from database
        }
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

