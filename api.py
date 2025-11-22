"""
Binance Bot API
==============
This module provides a REST API to interact with the Binance bot functionality.
"""

import os
import sys
import webbrowser
import threading
import time
from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from dotenv import load_dotenv

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import our modules
from src.market_orders import place_market_order, get_market_price
from src.limit_orders import place_limit_order, cancel_limit_order
from src.advanced.grid_strategy import setup_grid_orders, cancel_all_grid_orders
from src.utils.logger import setup_logger, log_error
from src.utils.errors import format_error_message

# Load environment variables
load_dotenv()

# Configure logging
logger = setup_logger('api', 'api.log')

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

def open_browser():
    """Open the frontend dashboard in the default web browser."""
    time.sleep(2)  # Wait for the server to start
    webbrowser.open('file:///C:/Users/surjy/OneDrive/Desktop/project%20for%20office/surjy_binance_bot/frontend/index.html')

@app.route('/', methods=['GET'])
def index():
    """Root endpoint that redirects to frontend dashboard."""
    return """<!DOCTYPE html>
<html>
<head>
    <title>Binance Bot API</title>
</head>
<body>
    <h1>Binance Trading Bot API is running</h1>
    <p>Dashboard is opening in your browser...</p>
    <p>If it doesn't open automatically, <a href=\"file:///C:/Users/surjy/OneDrive/Desktop/project%20for%20office/surjy_binance_bot/frontend/index.html\">click here to access the Dashboard</a></p>
    <p>API Documentation:</p>
    <ul>
        <li><a href=\"/api/health\">Health Check</a></li>
        <li><a href=\"/api/market-price/BTCUSDT\">Market Price</a></li>
        <li><a href=\"/api/logs\">Logs</a></li>
    </ul>
</body>
</html>""", 200, {'Content-Type': 'text/html'}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "message": "Binance Bot API is running"})

@app.route('/api/market-price/<symbol>', methods=['GET'])
def get_price(symbol):
    """Get current market price for a symbol."""
    try:
        price = get_market_price(symbol)
        return jsonify({
            "symbol": symbol,
            "price": price
        })
    except Exception as e:
        log_error(logger, e, "get_price API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/market-order', methods=['POST'])
def market_order():
    """Place a market order."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['symbol', 'quantity', 'side']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        symbol = data['symbol']
        quantity = data['quantity']
        side = data['side']
        
        # Place market order
        result = place_market_order(symbol, quantity, side)
        
        return jsonify({
            "message": "Market order placed successfully",
            "order": result
        })
    except Exception as e:
        log_error(logger, e, "market_order API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/limit-order', methods=['POST'])
def limit_order():
    """Place a limit order."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['symbol', 'quantity', 'price', 'side']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        symbol = data['symbol']
        quantity = data['quantity']
        price = data['price']
        side = data['side']
        
        # Place limit order
        result = place_limit_order(symbol, quantity, price, side)
        
        return jsonify({
            "message": "Limit order placed successfully",
            "order": result
        })
    except Exception as e:
        log_error(logger, e, "limit_order API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/cancel-order', methods=['POST'])
def cancel_order():
    """Cancel a limit order."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['symbol', 'order_id']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        symbol = data['symbol']
        order_id = data['order_id']
        
        # Cancel limit order
        result = cancel_limit_order(symbol, order_id)
        
        return jsonify({
            "message": "Order cancelled successfully",
            "result": result
        })
    except Exception as e:
        log_error(logger, e, "cancel_order API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/grid-setup', methods=['POST'])
def grid_setup():
    """Set up grid orders."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['symbol', 'lower_price', 'upper_price', 'grid_levels', 'quantity_per_order']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        symbol = data['symbol']
        lower_price = data['lower_price']
        upper_price = data['upper_price']
        grid_levels = data['grid_levels']
        quantity_per_order = data['quantity_per_order']
        
        # Set up grid orders
        result = setup_grid_orders(symbol, lower_price, upper_price, grid_levels, quantity_per_order)
        
        return jsonify({
            "message": "Grid orders set up successfully",
            "result": result
        })
    except Exception as e:
        log_error(logger, e, "grid_setup API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/grid-cancel', methods=['POST'])
def grid_cancel():
    """Cancel all grid orders."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['symbol']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        symbol = data['symbol']
        
        # Cancel all grid orders
        result = cancel_all_grid_orders(symbol)
        
        return jsonify({
            "message": "All grid orders cancelled successfully",
            "result": result
        })
    except Exception as e:
        log_error(logger, e, "grid_cancel API")
        return jsonify({"error": format_error_message(e)}), 400

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get recent log entries."""
    try:
        # Read the last 50 lines from the log file
        log_file = 'bot.log'
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                lines = f.readlines()
                # Get last 50 lines
                recent_logs = lines[-50:] if len(lines) > 50 else lines
                return jsonify({"logs": recent_logs})
        else:
            return jsonify({"logs": []})
    except Exception as e:
        log_error(logger, e, "get_logs API")
        return jsonify({"error": format_error_message(e)}), 400

if __name__ == '__main__':
    # Only open browser when not in reloader context
    if os.environ.get('WERKZEUG_RUN_MAIN') != 'true':
        # Start a thread to open the browser
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
    
    # Start the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)