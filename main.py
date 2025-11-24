import uvicorn
import psutil
import os
import json
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logger import setup_logging, get_logger
from app.core.middleware import RequestLoggingMiddleware, SecurityMiddleware, RequestValidationMiddleware
from app.api.routes import api_router
from app.database.oracle import oracle_db

# Initialize logging
setup_logging()
logger = get_logger("app")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """
    Application lifespan context manager for managing startup and shutdown events.
    """
    # Startup logic
    logger.info("Starting application...")
    try:
        yield  # Application runs while yielding
    except Exception as e:
        logger.error(f"Unexpected error during app runtime: {e}")
    finally:
        # Shutdown logic
        logger.info("Shutting down application...")
        logger.info("Application shutdown complete.")


# Create FastAPI application
# Disable docs in production (case-insensitive check)
is_production = settings.ENVIRONMENT.lower() == "production"
docs_url = "/docs" if not is_production else None
redoc_url = "/redoc" if not is_production else None
openapi_url = "/api/v1/openapi.json" if not is_production else None

logger.info("Creating FastAPI application")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="FastAPI application with Oracle support, clean architecture, and comprehensive logging",
    version=settings.VERSION,
    lifespan=lifespan,
    docs_url=docs_url,
    redoc_url=redoc_url,
    openapi_url=openapi_url,
)

# Add custom middleware (order matters - first added is outermost)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityMiddleware)
app.add_middleware(RequestValidationMiddleware)
logger.info("Custom middleware configured")

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logger.info("CORS middleware configured")

# Include routers
app.include_router(api_router, prefix=settings.API_PREFIX)
logger.info("API routes included")


@app.get("/health", tags=["Health Check"])
async def health_check():
    """
    Comprehensive health check for application monitoring
    Returns application status, database connectivity, and system resources
    """
    logger.debug("Health check endpoint called")
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": "FastAPI application is running",
        "worker_pid": os.getpid(),
        "memory_mb": round(psutil.Process().memory_info().rss / 1024 / 1024, 2),
        "version": settings.VERSION
    }
    
    # Test Oracle database connectivity
    try:
        if oracle_db.health_check():
            health_status["database"] = "connected"
        else:
            health_status["status"] = "degraded"
            health_status["database"] = "connection_failed"
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["database"] = "error"
        health_status["database_error"] = str(e)
        logger.error(f"Health check database error: {e}")
    
    # Check memory usage warning
    if health_status["memory_mb"] > 500:
        health_status["status"] = "warning" if health_status["status"] == "healthy" else health_status["status"]
        health_status["warning"] = "High memory usage"
    
    # Set appropriate HTTP status code
    status_code = 200
    if health_status["status"] == "degraded":
        status_code = 503  # Service Unavailable
    elif health_status["status"] == "warning":
        status_code = 200  # OK but with warnings
    
    return Response(
        content=json.dumps(health_status),
        media_type="application/json",
        status_code=status_code
    )


logger.info("FastAPI application created successfully")

if __name__ == "__main__":
    import socket
    
    def find_available_port(start_port=8000, max_port=8010):
        """Find an available port starting from start_port"""
        for port in range(start_port, max_port):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind(("localhost", port))
                    return port
                except OSError:
                    continue
        return start_port  # Fallback to original port
    
    port = find_available_port()
    logger.info(f"Starting server on port {port}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0", 
        port=port,
        reload=True,
        log_level="info"
    )