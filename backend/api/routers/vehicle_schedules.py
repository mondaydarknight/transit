from typing import Annotated

from fastapi import APIRouter, Depends, Query

from backend.api.deps import get_vehicle_schedule_service
from backend.api.routers.mappers import (
    to_list_vehicle_schedules_query,
    to_list_vehicle_schedules_response,
)
from backend.api.routers.schemas import (
    ErrorResponse,
    ListVehicleSchedulesRequest,
    ListVehicleSchedulesResponse as ListVehicleSchedulesResponseSchema,
)
from backend.application.service import Service

router = APIRouter()


@router.get(
    "/admin/vehicle-schedules",
    response_model=ListVehicleSchedulesResponseSchema,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request input"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def list_vehicle_schedules(
    params: Annotated[ListVehicleSchedulesRequest, Query()],
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> ListVehicleSchedulesResponseSchema:
    query = to_list_vehicle_schedules_query(params)
    result = await service.list(query)
    return to_list_vehicle_schedules_response(result)
