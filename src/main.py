import os
import sys
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
from contextlib import asynccontextmanager

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.database import init_db
from src.utils.logger import setup_logger

# Setup logging
logger = setup_logger('api', 'api.log')

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Binance Bot API...")
    init_db()
    yield
    # Shutdown
    logger.info("Shutting down Binance Bot API...")

from src.routers import orders, strategies, logs, wallet, api_validation, stop_limit, oco_orders, twap

app = FastAPI(
    title="Binance Bot API",
    description="Advanced Binance Trading Bot API",
    version="2.0.0",
    lifespan=lifespan
)

app.include_router(orders.router)
app.include_router(strategies.router)
app.include_router(logs.router)
app.include_router(wallet.router)
app.include_router(api_validation.router)
app.include_router(stop_limit.router, prefix="/api/stop-limit", tags=["stop-limit"])
app.include_router(oco_orders.router, prefix="/api/oco", tags=["oco"])
app.include_router(twap.router, prefix="/api/twap", tags=["twap"])

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo for now, or handle commands
            await websocket.send_text(f"Message received: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/health")
async def health_check():
    """Enhanced health check with system status"""
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    return {
        "status": "healthy",
        "version": "2.0.0",
        "api_configured": bool(os.getenv('BINANCE_API_KEY') and os.getenv('BINANCE_API_SECRET')),
        "websocket_active": len(manager.active_connections) > 0,
        "active_connections": len(manager.active_connections)
    }

# Serve the frontend build
app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
