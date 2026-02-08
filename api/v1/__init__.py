from fastapi import APIRouter
from api.v1.routes import provider, appointments, orchestrator, webhooks, agents, tools

api_router = APIRouter()
api_router.include_router(provider.router, prefix="/providers", tags=["providers"])
api_router.include_router(appointments.router, prefix="/appointments", tags=["appointments"])
api_router.include_router(orchestrator.router, prefix="", tags=["orchestrator"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(tools.router, prefix="/tools", tags=["tools"])