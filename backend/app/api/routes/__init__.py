from fastapi import APIRouter

from app.api.routes.auth_router import router as auth_router
from app.api.routes.health_router import router as health_router
from app.api.routes.meeting_router import router as meeting_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(meeting_router)

# Registered as new resources land:
#   from app.api.routes.search_router import router as search_router
#   from app.api.routes.analytics_router import router as analytics_router
# api_v1_router.include_router(search_router)
# api_v1_router.include_router(analytics_router)
