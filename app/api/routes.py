from fastapi import APIRouter
from app.api import margin_routes

api_router = APIRouter()

api_router.include_router(margin_routes.router, prefix="/margin-accounts", tags=["margin-accounts"])