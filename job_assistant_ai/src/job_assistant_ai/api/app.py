"""
Job Assistant AI - FastAPI Application

REST API server for automated job application generation.
Provides endpoints for job analysis and complete application package creation.
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from job_assistant_ai.api.models import HealthResponse
from job_assistant_ai.api.rate_limit import RateLimitMiddleware


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Application lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    
    Handles startup and shutdown events:
    - Startup: Load models, initialize connections
    - Shutdown: Cleanup resources
    """
    # Startup
    logger.info("=" * 70)
    logger.info("🚀 Job Assistant AI API Starting...")
    logger.info("=" * 70)
    logger.info("Environment: Production")
    logger.info("Version: 1.0.0")
    logger.info("Initializing CrewAI agents...")
    
    # Pre-load environment to ensure API keys are available
    from dotenv import load_dotenv
    from pathlib import Path
    env_path = Path(__file__).parent.parent.parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
    logger.info("✅ Environment variables loaded")
    
    # Verify crew can be initialized
    try:
        from job_assistant_ai.crew import JobAssistantAi
        crew = JobAssistantAi()
        logger.info("✅ CrewAI agents initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize CrewAI agents: {e}")
        raise
    
    logger.info("✅ API Ready to accept requests")
    logger.info("=" * 70)
    
    yield  # Application runs here
    
    # Shutdown
    logger.info("=" * 70)
    logger.info("🛑 Job Assistant AI API Shutting down...")
    logger.info("=" * 70)


# Create FastAPI application
app = FastAPI(
    title="Job Assistant AI API",
    description="""
    **Automated Job Application Generation for Pakistani Tech Market**
    
    Generate complete job application packages in under 60 seconds:
    - ATS-optimized resumes tailored to job requirements
    - Professional cover letters (250-350 words)
    - Similar job recommendations with application tips
    
    ## Features
    - Multi-agent AI system using CrewAI
    - Document processing (PDF, DOCX, TXT)
    - Web search integration for current job listings
    - Pakistani market expertise (PKR salaries, local companies)
    
    ## Rate Limits
    - Job Analysis: 10 requests/minute
    - Application Generation: 5 requests/hour
    
    ## Powered By
    - CrewAI 0.203.2 - Multi-agent orchestration
    - Groq (Llama 3.3 70B) - LLM inference
    - Serper API - Web search
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    contact={
        "name": "Job Assistant AI",
        "email": "support@jobassistant.ai"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
)


# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:8000",  # FastAPI dev server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
        # Add production domains here
        # "https://yourdomain.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Process-Time", "X-Request-ID"],
    max_age=600,  # Cache preflight requests for 10 minutes
)


# Rate Limiting Middleware
app.add_middleware(RateLimitMiddleware)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    Add processing time to response headers
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}"
    return response


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log all incoming requests and responses
    """
    logger.info(f"📥 {request.method} {request.url.path} - Client: {request.client.host}")
    
    try:
        response = await call_next(request)
        logger.info(
            f"📤 {request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {response.headers.get('X-Process-Time', 'N/A')}s"
        )
        return response
    except Exception as e:
        logger.error(f"❌ {request.method} {request.url.path} - Error: {str(e)}")
        raise


# EXCEPTION HANDLERS

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handle HTTP exceptions with consistent JSON responses
    """
    logger.error(f"HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code,
            "path": str(request.url.path)
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle request validation errors (Pydantic validation failures)
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(f"Validation error on {request.url.path}: {errors}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": "Request validation failed",
            "details": errors,
            "path": str(request.url.path)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle all uncaught exceptions
    """
    logger.exception(f"Unhandled exception on {request.url.path}: {exc}")
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
            "message": str(exc),
            "path": str(request.url.path)
        }
    )


# ROOT ENDPOINT

@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "name": "Job Assistant AI API",
        "version": "1.0.0",
        "status": "online",
        "documentation": "/docs",
        "health_check": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    
    Returns API status and version information.
    """
    return HealthResponse(
        status="healthy",
        version="1.0.0"
    )


# Import and include routers (will be created next)
try:
    from job_assistant_ai.api.routes import router as api_router
    app.include_router(api_router, prefix="/api/v1", tags=["Job Assistant"])
    logger.info("✅ API routes registered")
except ImportError:
    logger.warning("⚠️ API routes not yet implemented")


# Development server runner
if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting development server...")
    uvicorn.run(
        "job_assistant_ai.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True
    )
