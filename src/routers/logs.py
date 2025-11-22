from fastapi import APIRouter, HTTPException
import os
from src.utils.logger import setup_logger

router = APIRouter(
    prefix="/api/system",
    tags=["system"]
)

logger = setup_logger('system_router', 'api.log')

@router.get("/logs")
async def get_logs(lines: int = 50):
    try:
        log_file = 'bot.log'
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                all_lines = f.readlines()
                recent_logs = all_lines[-lines:] if len(all_lines) > lines else all_lines
                return {"logs": [line.strip() for line in recent_logs]}
        else:
            return {"logs": []}
    except Exception as e:
        logger.error(f"Error reading logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
