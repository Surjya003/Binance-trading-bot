import argparse
import sys
import os
from dotenv import load_dotenv

# Add src to path to ensure imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.logger import setup_logger
from market_orders import place_market_order
from limit_orders import place_limit_order
from advanced.stop_limit import place_stop_limit_order
from advanced.oco import place_oco_order
from advanced.twap import place_twap_order
from advanced.grid_strategy import setup_grid_orders

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logger('cli', 'bot.log')

def main():
    parser = argparse.ArgumentParser(description="Binance Trading Bot CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Market Order
    market_parser = subparsers.add_parser("market", help="Place a Market Order")
    market_parser.add_argument("symbol", type=str, help="Trading pair (e.g., BTCUSDT)")
    market_parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order side")
    market_parser.add_argument("quantity", type=float, help="Quantity to trade")

    # Limit Order
    limit_parser = subparsers.add_parser("limit", help="Place a Limit Order")
    limit_parser.add_argument("symbol", type=str, help="Trading pair")
    limit_parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order side")
    limit_parser.add_argument("quantity", type=float, help="Quantity to trade")
    limit_parser.add_argument("price", type=float, help="Limit price")

    # Stop-Limit Order
    stop_limit_parser = subparsers.add_parser("stop-limit", help="Place a Stop-Limit Order")
    stop_limit_parser.add_argument("symbol", type=str, help="Trading pair")
    stop_limit_parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order side")
    stop_limit_parser.add_argument("quantity", type=float, help="Quantity to trade")
    stop_limit_parser.add_argument("stop_price", type=float, help="Stop trigger price")
    stop_limit_parser.add_argument("limit_price", type=float, help="Limit execution price")

    # OCO Order
    oco_parser = subparsers.add_parser("oco", help="Place an OCO Order")
    oco_parser.add_argument("symbol", type=str, help="Trading pair")
    oco_parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order side")
    oco_parser.add_argument("quantity", type=float, help="Quantity to trade")
    oco_parser.add_argument("limit_price", type=float, help="Take profit limit price")
    oco_parser.add_argument("stop_price", type=float, help="Stop loss trigger price")
    oco_parser.add_argument("stop_limit_price", type=float, help="Stop loss limit price")

    # TWAP Order
    twap_parser = subparsers.add_parser("twap", help="Place a TWAP Order")
    twap_parser.add_argument("symbol", type=str, help="Trading pair")
    twap_parser.add_argument("side", type=str, choices=["BUY", "SELL"], help="Order side")
    twap_parser.add_argument("total_quantity", type=float, help="Total quantity to trade")
    twap_parser.add_argument("interval_minutes", type=int, help="Interval between orders in minutes")
    twap_parser.add_argument("num_intervals", type=int, help="Number of intervals")

    # Grid Strategy
    grid_parser = subparsers.add_parser("grid", help="Setup Grid Trading Strategy")
    grid_parser.add_argument("symbol", type=str, help="Trading pair")
    grid_parser.add_argument("lower_price", type=float, help="Lower price range")
    grid_parser.add_argument("upper_price", type=float, help="Upper price range")
    grid_parser.add_argument("grid_levels", type=int, help="Number of grid levels")
    grid_parser.add_argument("quantity_per_order", type=float, help="Quantity per grid order")

    # Backtest
    backtest_parser = subparsers.add_parser("backtest", help="Run Backtest")
    backtest_parser.add_argument("strategy", choices=["grid"], help="Strategy to test")
    backtest_parser.add_argument("symbol", type=str, help="Trading pair")
    backtest_parser.add_argument("start_date", type=str, help="Start date (e.g., '1 Jan, 2023')")
    backtest_parser.add_argument("end_date", type=str, help="End date (e.g., '1 Feb, 2023')")
    backtest_parser.add_argument("--lower", type=float, help="Grid Lower Price")
    backtest_parser.add_argument("--upper", type=float, help="Grid Upper Price")
    backtest_parser.add_argument("--levels", type=int, default=5, help="Grid Levels")
    backtest_parser.add_argument("--qty", type=float, default=0.001, help="Qty per order")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "market":
            print(f"Executing Market Order: {args.side} {args.quantity} {args.symbol}")
            result = place_market_order(args.symbol, args.quantity, args.side)
            print(f"Success: {result}")

        elif args.command == "limit":
            print(f"Executing Limit Order: {args.side} {args.quantity} {args.symbol} @ {args.price}")
            result = place_limit_order(args.symbol, args.quantity, args.price, args.side)
            print(f"Success: {result}")

        elif args.command == "stop-limit":
            print(f"Executing Stop-Limit Order: {args.side} {args.quantity} {args.symbol} Stop: {args.stop_price} Limit: {args.limit_price}")
            result = place_stop_limit_order(args.symbol, args.quantity, args.stop_price, args.limit_price, args.side)
            print(f"Success: {result}")

        elif args.command == "oco":
            print(f"Executing OCO Order: {args.side} {args.quantity} {args.symbol}")
            print(f"  Take Profit: {args.limit_price}")
            print(f"  Stop Loss: {args.stop_price} (Limit: {args.stop_limit_price})")
            result = place_oco_order(args.symbol, args.quantity, args.limit_price, args.stop_price, args.stop_limit_price, args.side)
            print(f"Success: {result}")

        elif args.command == "twap":
            print(f"Executing TWAP Strategy: {args.side} {args.total_quantity} {args.symbol}")
            print(f"  {args.num_intervals} orders every {args.interval_minutes} minutes")
            result = place_twap_order(args.symbol, args.total_quantity, args.interval_minutes, args.num_intervals, args.side)
            print(f"Success: {result}")

        elif args.command == "grid":
            print(f"Setting up Grid Strategy: {args.symbol}")
            print(f"  Range: {args.lower_price} - {args.upper_price}")
            print(f"  Levels: {args.grid_levels}, Qty/Order: {args.quantity_per_order}")
            result = setup_grid_orders(args.symbol, args.lower_price, args.upper_price, args.grid_levels, args.quantity_per_order)
            print(f"Success: {result}")

        elif args.command == "backtest":
            from backtest.backtester import Backtester
            print(f"Running Backtest: {args.strategy} on {args.symbol}")
            bt = Backtester(args.symbol, args.start_date, args.end_date)
            
            if args.strategy == "grid":
                if not (args.lower and args.upper):
                    print("Error: --lower and --upper prices required for grid backtest")
                    sys.exit(1)
                results = bt.run_grid_strategy(args.lower, args.upper, args.levels, args.qty)
                
            print("\nBacktest Results:")
            print(f"Initial Balance: ${results['initial_balance']:.2f}")
            print(f"Final Balance:   ${results['final_balance']:.2f}")
            print(f"ROI:             {results['roi']:.2f}%")
            print(f"Total Trades:    {results['trades']}")

    except Exception as e:
        print(f"Error: {str(e)}")
        logger.error(f"CLI execution error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
