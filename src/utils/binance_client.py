"""
Binance Client Utility
======================

This module provides a centralized way to create Binance Client instances
with proper timestamp synchronization and configuration.

The Binance API requires timestamp synchronization to prevent replay attacks.
This utility automatically handles time offset calculation and configures
the client with appropriate recvWindow settings.
"""

import os
import time
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Load environment variables
load_dotenv()

# Cache for time offset
_time_offset = None
_last_sync_time = None
SYNC_INTERVAL = 300  # Re-sync every 5 minutes


def get_server_time_offset():
    """
    Calculate the time offset between local system and Binance servers.
    
    Returns:
        int: Time offset in milliseconds
    """
    global _time_offset, _last_sync_time
    
    # Return cached offset if recently synced
    current_time = time.time()
    if _time_offset is not None and _last_sync_time is not None:
        if current_time - _last_sync_time < SYNC_INTERVAL:
            return _time_offset
    
    try:
        # Create a temporary client to get server time
        api_key = os.getenv('BINANCE_API_KEY')
        api_secret = os.getenv('BINANCE_API_SECRET')
        
        if not api_key or not api_secret:
            # If no API keys, return 0 offset
            return 0
        
        temp_client = Client(api_key, api_secret)
        server_time = temp_client.get_server_time()
        
        # Calculate offset
        local_time = int(time.time() * 1000)
        server_timestamp = server_time['serverTime']
        offset = server_timestamp - local_time
        
        # Cache the offset
        _time_offset = offset
        _last_sync_time = current_time
        
        return offset
    except Exception as e:
        # If sync fails, return 0 and log the error
        print(f"Warning: Failed to sync time with Binance server: {e}")
        return 0


def get_binance_client(recv_window=60000):
    """
    Create a properly configured Binance Client instance with timestamp synchronization.
    
    Args:
        recv_window (int): The receive window in milliseconds (default: 60000 = 60 seconds)
                          This is the maximum time difference allowed between request timestamp
                          and server time. Larger values are more forgiving of clock drift.
    
    Returns:
        Client: Configured Binance Client instance
        
    Raises:
        ValueError: If API keys are not configured
        BinanceAPIException: If there's an error connecting to Binance
    """
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        raise ValueError("Binance API keys not configured. Please set BINANCE_API_KEY and BINANCE_API_SECRET in .env file")
    
    # Get time offset for synchronization
    time_offset = get_server_time_offset()
    
    # Create client with timestamp offset
    client = Client(api_key, api_secret)
    
    # Set the time offset to synchronize with Binance servers
    if time_offset != 0:
        client.timestamp_offset = time_offset
    
    # Note: recvWindow is set per-request in python-binance, not on the client
    # We'll document this for users of this function
    
    return client


def test_connection():
    """
    Test the Binance API connection and return connection status.
    
    Returns:
        dict: Connection status information
    """
    try:
        client = get_binance_client()
        
        # Test by getting account info
        account = client.get_account()
        
        return {
            "status": "success",
            "connected": True,
            "message": "Successfully connected to Binance API",
            "account_type": account.get('accountType', 'SPOT'),
            "can_trade": account.get('canTrade', False)
        }
        
        # Check Futures permissions
        try:
            client.futures_account()
            result["futures_enabled"] = True
        except BinanceAPIException as e:
            if e.code == -2015:
                result["futures_enabled"] = False
                result["warning"] = "Futures trading not enabled or IP restricted."
            else:
                result["futures_enabled"] = False
                result["warning"] = f"Futures check failed: {e}"
                
        return result
    except ValueError as e:
        return {
            "status": "error",
            "connected": False,
            "message": str(e),
            "error_type": "configuration"
        }
    except BinanceAPIException as e:
        return {
            "status": "error",
            "connected": False,
            "message": f"Binance API Error: {str(e)}",
            "error_type": "api",
            "error_code": e.code if hasattr(e, 'code') else None
        }
    except Exception as e:
        return {
            "status": "error",
            "connected": False,
            "message": f"Connection error: {str(e)}",
            "error_type": "unknown"
        }


if __name__ == "__main__":
    # Test the connection when run directly
    result = test_connection()
    print(f"Connection test result: {result}")
