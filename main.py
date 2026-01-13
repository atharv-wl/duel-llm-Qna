"""
FastAPI Server Entry Point

Run this file to start the Dual-LLM Q&A Agents API server.
"""

import uvicorn
from src.config import settings


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.reload
    )
