from typing import Annotated

from fastapi import APIRouter, Depends, Query

from backend.api.deps import get_vehicle_schedule_service
from backend.api.routers.mappers import (
    to_list_vehicle_schedules_query,
    to_list_vehicle_schedules_response,
    to_create_vehicle_schedule_command,
    to_update_vehicle_schedule_command,
    to_vehicle_schedule,
    to_vehicles,
    to_locations,
    to_blocks,
    to_patch_block_command,
    to_block,
)
from backend.api.routers.schemas import (
    CreateVehicleScheduleRequest,
    ErrorResponse,
    ListVehicleSchedulesRequest,
    ListVehicleSchedulesResponse as ListVehicleSchedulesResponseSchema,
    UpdateVehicleScheduleRequest,
    VehicleSchedule as VehicleScheduleSchema,
    Vehicle as VehicleSchema,
    Location as LocationSchema,
    Block as BlockSchema,
    PatchBlockRequest,
)
from backend.application.service import Service

router = APIRouter()


@router.get("/admin/vehicles", response_model=list[VehicleSchema])
async def list_vehicles(
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> list[VehicleSchema]:
    vehicles = await service.list_vehicles()
    return to_vehicles(vehicles)


@router.get("/admin/locations", response_model=list[LocationSchema])
async def list_locations(
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> list[LocationSchema]:
    locations = await service.list_locations()
    return to_locations(locations)


@router.get("/admin/blocks", response_model=list[BlockSchema])
async def list_blocks(
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> list[BlockSchema]:
    blocks = await service.list_blocks()
    return to_blocks(blocks)


@router.patch(
    "/admin/blocks/{block_id}",
    response_model=BlockSchema,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid traversal time"},
        404: {"model": ErrorResponse, "description": "Block not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def patch_block(
    block_id: int,
    request: PatchBlockRequest,
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> BlockSchema:
    command = to_patch_block_command(request)
    block = await service.patch_block(block_id, command)
    return to_block(block)


@router.post(
    "/admin/vehicle-schedules",
    response_model=VehicleScheduleSchema,
    status_code=201,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request input"},
        422: {"model": ErrorResponse, "description": "Schedule conflict"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def create_vehicle_schedule(
    request: CreateVehicleScheduleRequest,
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> VehicleScheduleSchema:
    command = to_create_vehicle_schedule_command(request)
    schedule = await service.create_vehicle_schedule(command)
    return to_vehicle_schedule(schedule)


@router.put(
    "/admin/vehicle-schedules/{vehicle_schedule_id}",
    response_model=VehicleScheduleSchema,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request input"},
        404: {"model": ErrorResponse, "description": "Vehicle schedule not found"},
        422: {"model": ErrorResponse, "description": "Schedule conflict or expired"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def update_vehicle_schedule(
    vehicle_schedule_id: int,
    request: UpdateVehicleScheduleRequest,
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> VehicleScheduleSchema:
    command = to_update_vehicle_schedule_command(request)
    schedule = await service.update_vehicle_schedule(vehicle_schedule_id, command)
    return to_vehicle_schedule(schedule)


@router.get(
    "/admin/vehicle-schedules/{vehicle_schedule_id}",
    response_model=VehicleScheduleSchema,
    responses={
        404: {"model": ErrorResponse, "description": "Vehicle schedule not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def get_vehicle_schedule(
    vehicle_schedule_id: int,
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> VehicleScheduleSchema:
    schedule = await service.get(vehicle_schedule_id)
    return to_vehicle_schedule(schedule)


@router.delete(
    "/admin/vehicle-schedules/{vehicle_schedule_id}",
    responses={
        200: {"description": "Vehicle schedule deleted"},
        404: {"model": ErrorResponse, "description": "Vehicle schedule not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def delete_vehicle_schedule(
    vehicle_schedule_id: int,
    service: Annotated[Service, Depends(get_vehicle_schedule_service)],
) -> dict:
    await service.delete_vehicle_schedule(vehicle_schedule_id)
    return {}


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
