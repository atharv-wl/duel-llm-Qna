"""
FastAPI Application Module

This module contains the main FastAPI application instance and all API endpoints
for the dual LLM Q&A agents service.

Endpoints:
    GET  /: Root endpoint with API information and health check
    POST /run-session: Start a new Q&A session with dual LLM agents
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import logging
import os

from src.config import settings
from src.schemas import SessionRequest, SessionResponse, ErrorResponse
from src.agents import run_qa_session

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Dual-LLM Q&A Agents API",
    description="Service that orchestrates Question and Answer LLM agents to generate Q&A pairs.",
    version="1.0.0",
)

# Add CORS middleware to allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", tags=["Health"])
async def health_check():
    """
    Health check endpoint - redirects to UI.
    
    Returns basic service information and status.
    """
    from fastapi.responses import FileResponse
    return FileResponse('static/index.html')


@app.post(
    "/run-session",
    response_model=SessionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid input"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    tags=["Q&A Session"]
)
async def run_session(request: SessionRequest):
    """
    Run a Q&A session with dual LLM agents.
    
    This endpoint orchestrates a conversation loop between a Question-Agent
    and an Answer-Agent to generate question-answer pairs on a given subject.
    
    Args:
        request: SessionRequest containing subject, num_pairs, and difficulty
        
    Returns:
        SessionResponse containing the subject, number of pairs, and the Q&A pairs
        
    Raises:
        HTTPException: 400 for invalid input, 500 for internal errors
    """
    try:
        # Additional validation beyond Pydantic
        if not request.subject or not request.subject.strip():
            logger.warning("Received request with empty subject")
            raise HTTPException(
                status_code=400,
                detail="Subject cannot be empty"
            )
        
        if request.num_pairs <= 0:
            logger.warning(f"Received request with invalid num_pairs: {request.num_pairs}")
            raise HTTPException(
                status_code=400,
                detail="num_pairs must be greater than 0"
            )
        
        if request.num_pairs > settings.max_pairs:
            logger.warning(f"Received request exceeding max_pairs limit: {request.num_pairs}")
            raise HTTPException(
                status_code=400,
                detail=f"num_pairs cannot exceed {settings.max_pairs}"
            )
        
        # Check API key presence from settings
        api_key = settings.openai_api_key
        if not api_key or not api_key.strip():
            logger.error("OPENAI_API_KEY not configured in environment")
            raise HTTPException(
                status_code=500,
                detail="LLM API key not configured"
            )
        
        logger.info(
            f"Starting Q&A session: subject='{request.subject}', "
            f"num_pairs={request.num_pairs}, difficulty='{request.difficulty}'"
        )
        
        # Call orchestration function
        result = await run_qa_session(
            subject=request.subject,
            num_pairs=request.num_pairs,
            difficulty=request.difficulty,
            api_key=settings.openai_api_key
        )
        
        logger.info(
            f"Q&A session completed successfully: {result['num_pairs']} pairs generated"
        )
        
        # Return SessionResponse
        return SessionResponse(**result)
        
    except HTTPException:
        # Re-raise HTTPException directly (FastAPI will handle)
        raise
        
    except Exception as e:
        # Log the full exception
        logger.error(
            f"Unexpected error during Q&A session: {str(e)}",
            exc_info=True
        )
        
        # Return 500 error
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unexpected errors.
    
    Catches any unhandled exceptions and returns a structured error response.
    """
    logger.error(
        f"Unhandled exception on {request.method} {request.url.path}: {str(exc)}",
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred",
            "status_code": 500
        },
    )


# Uvicorn entry point for local development
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.reload
    )
