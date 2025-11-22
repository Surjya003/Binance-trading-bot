from fastapi import APIRouter, HTTPException
from binance.exceptions import BinanceAPIException
import os
from dotenv import load_dotenv
from src.utils.logger import setup_logger
from src.utils.binance_client import get_binance_client

router = APIRouter(
    prefix="/api/validation",
    tags=["validation"]
)

logger = setup_logger('validation_router', 'api.log')

load_dotenv()
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

@router.get("/test-connection")
async def test_connection():
    """Test Binance API connection and return account status"""
    try:
        if not api_key or not api_secret:
            return {
                "status": "error",
                "connected": False,
                "message": "API keys not configured. Please set BINANCE_API_KEY and BINANCE_API_SECRET in .env file",
                "has_keys": False
            }
        
        # Mask API key for display
        masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
        
        try:
            client = get_binance_client()
            
            # Test connection by getting account info
            account = client.get_account()
            
            # Get account permissions
            permissions = account.get('permissions', [])
            
            # Check if we can access futures
            can_trade = account.get('canTrade', False)
            can_withdraw = account.get('canWithdraw', False)
            can_deposit = account.get('canDeposit', False)
            
            return {
                "status": "success",
                "connected": True,
                "message": "Successfully connected to Binance API",
                "has_keys": True,
                "api_key_masked": masked_key,
                "account_type": account.get('accountType', 'SPOT'),
                "permissions": {
                    "can_trade": can_trade,
                    "can_withdraw": can_withdraw,
                    "can_deposit": can_deposit,
                    "enabled_permissions": permissions
                },
                "maker_commission": account.get('makerCommission', 0),
                "taker_commission": account.get('takerCommission', 0)
            }
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error during validation: {e}")
            return {
                "status": "error",
                "connected": False,
                "message": f"Binance API Error: {str(e)}",
                "has_keys": True,
                "api_key_masked": masked_key,
                "error_code": e.code if hasattr(e, 'code') else None
            }
            
    except Exception as e:
        logger.error(f"Error testing connection: {e}")
        return {
            "status": "error",
            "connected": False,
            "message": f"Connection test failed: {str(e)}",
            "has_keys": bool(api_key and api_secret)
        }

@router.get("/api-status")
async def get_api_status():
    """Get basic API key configuration status"""
    has_key = bool(api_key and api_key.strip())
    has_secret = bool(api_secret and api_secret.strip())
    
    return {
        "has_api_key": has_key,
        "has_api_secret": has_secret,
        "configured": has_key and has_secret,
        "api_key_masked": api_key[:8] + "..." + api_key[-4:] if has_key and len(api_key) > 12 else None
    }
