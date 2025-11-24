import time
import uuid
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logger import get_logger

logger = get_logger("middleware")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all incoming requests and responses
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate unique request ID
        request_id = str(uuid.uuid4())[:8]
        start_time = time.time()
        
        # Add request ID to request state
        request.state.request_id = request_id
        
        # Log incoming request
        logger.info(
            f"REQUEST [{request_id}] {request.method} {request.url.path} "
            f"from {request.client.host if request.client else 'unknown'}"
        )
        
        # Log query parameters if any
        if request.query_params:
            logger.debug(f"REQUEST [{request_id}] Query params: {dict(request.query_params)}")
        
        # Log headers (excluding sensitive ones)
        headers_to_log = {
            k: v for k, v in request.headers.items() 
            if k.lower() not in ['authorization', 'cookie', 'x-api-key']
        }
        logger.debug(f"REQUEST [{request_id}] Headers: {headers_to_log}")
        
        try:
            # Process the request
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response
            logger.info(
                f"RESPONSE [{request_id}] {response.status_code} "
                f"in {process_time:.3f}s"
            )
            
            # Add custom headers to response
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{process_time:.3f}"
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"ERROR [{request_id}] Exception occurred: {str(e)} "
                f"after {process_time:.3f}s"
            )
            
            # Return error response
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred",
                    "request_id": request_id
                },
                headers={
                    "X-Request-ID": request_id,
                    "X-Process-Time": f"{process_time:.3f}"
                }
            )


class SecurityMiddleware(BaseHTTPMiddleware):
    """
    Basic security middleware for adding security headers
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Add security headers
        response.headers.update({
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin"
        })
        
        return response


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """
    Basic request validation middleware
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Check for basic request validation
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")
            if not content_type.startswith("application/json") and request.url.path.startswith("/api/"):
                logger.warning(f"Invalid content-type: {content_type} for {request.method} {request.url.path}")
                return JSONResponse(
                    status_code=415,
                    content={
                        "error": "Unsupported Media Type",
                        "message": "Content-Type must be application/json for API endpoints"
                    }
                )
        
        return await call_next(request)