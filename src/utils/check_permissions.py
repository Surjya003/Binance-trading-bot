import os
import sys
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Add project root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.utils.binance_client import get_binance_client

def check_permissions():
    """
    Checks API key permissions and IP restrictions.
    """
    load_dotenv()
    
    print("Checking Binance API Permissions...")
    print("-" * 30)
    
    try:
        client = get_binance_client()
        
        # 1. Check Basic Connectivity & Account Info (Spot)
        print("\n[1] Checking Spot Account Access...")
        account = client.get_account()
        print("✅ Spot Account Access: OK")
        print(f"   - Account Type: {account.get('accountType', 'Unknown')}")
        print(f"   - Can Trade: {account.get('canTrade', False)}")
        print(f"   - Can Withdraw: {account.get('canWithdraw', False)}")
        print(f"   - Can Deposit: {account.get('canDeposit', False)}")
        
        # 2. Check Futures Connectivity
        print("\n[2] Checking Futures Account Access...")
        try:
            futures_account = client.futures_account()
            print("✅ Futures Account Access: OK")
            print(f"   - Total Wallet Balance: {futures_account.get('totalWalletBalance', '0.0')} USDT")
            print(f"   - Available Balance: {futures_account.get('availableBalance', '0.0')} USDT")
        except BinanceAPIException as e:
            if e.code == -2015:
                print("❌ Futures Access FAILED: Invalid API-key, IP, or permissions for action.")
                print("   -> Ensure 'Enable Futures' is checked in your API Key settings on Binance.")
                print("   -> Ensure your IP address is whitelisted if IP restriction is enabled.")
            else:
                print(f"❌ Futures Access FAILED: {e}")
            return

        # 3. Check Trading Permissions (Simulated)
        print("\n[3] Checking Trading Permissions...")
        print("   (Note: We cannot fully verify trading permissions without placing an order,")
        print("    but successful account access usually implies read permissions.)")
        
        if not account.get('canTrade'):
            print("⚠️ WARNING: 'canTrade' is False. You may not be able to place orders.")
        
        print("\n✅ API Key seems valid for Futures trading!")
        
    except BinanceAPIException as e:
        print(f"\n❌ API Check FAILED: {e}")
        if e.code == -2015:
            print("   -> Invalid API-key, IP, or permissions for action.")
        elif e.code == -2014:
            print("   -> API-key format invalid.")
        elif e.code == -1022:
            print("   -> Signature for this request is not valid (Check Secret Key).")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")

if __name__ == "__main__":
    check_permissions()
