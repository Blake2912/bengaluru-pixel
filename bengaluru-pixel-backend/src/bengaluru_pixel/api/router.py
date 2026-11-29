from fastapi import APIRouter
from bengaluru_pixel.api.routes import health, maps

api_router = APIRouter()

api_router.include_router(
    health.router,
    prefix="/health",
    tags=["Health"]
)

api_router.include_router(
    maps.router,
    prefix="/maps",
    tags=["Maps"]
)