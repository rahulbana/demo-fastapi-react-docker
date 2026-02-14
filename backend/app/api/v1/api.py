"""
API V1 Router Configuration
"""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, roles

api_router = APIRouter()

# Include routers
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)

__all__ = ["api_router"]
