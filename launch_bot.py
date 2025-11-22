#!/usr/bin/env python3
"""
Launcher script for the Binance Trading Bot.
Starts the API server and automatically opens the frontend dashboard.
"""

import os
import sys
import webbrowser
import subprocess
import time
import threading

def open_dashboard():
    """Open the frontend dashboard in the default web browser."""
    # Wait for the server to start
    time.sleep(3)
    # Open the frontend dashboard
    webbrowser.open('file:///C:/Users/surjy/OneDrive/Desktop/project%20for%20office/surjy_binance_bot/frontend/index.html')

def main():
    """Main function to start the bot."""
    print("Starting Binance Trading Bot...")
    print("Starting API server...")
    
    # Start a thread to open the dashboard
    dashboard_thread = threading.Thread(target=open_dashboard)
    dashboard_thread.daemon = True
    dashboard_thread.start()
    
    # Change to the project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Start the API server
    try:
        subprocess.run([sys.executable, 'api.py'], cwd=project_dir)
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)

if __name__ == '__main__':
    main()