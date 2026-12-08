from fastapi import FastAPI

from backend.api.errors import register_exception_handlers
from backend.api.routers.vehicle_schedules import router as vehicle_schedules_router

app = FastAPI(title="Vehicle Schedule API")
register_exception_handlers(app)
app.include_router(vehicle_schedules_router)
