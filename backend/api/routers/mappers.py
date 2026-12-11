from datetime import datetime, timedelta, timezone

from backend.application.dtos import (
    ListVehicleSchedulesQuery,
    Paging as ApplicationPaging,
    VehicleSchedule as ApplicationVehicleSchedule,
    CreateVehicleScheduleCommand,
    LegCommand,
    UpdateVehicleScheduleCommand,
    Vehicle as ApplicationVehicle,
    Location as ApplicationLocation,
    Block as ApplicationBlock,
    BlockEdge as ApplicationBlockEdge,
    PatchBlockCommand,
)
from backend.api.routers.schemas import (
    CreateVehicleScheduleRequest as CreateVehicleScheduleRequestSchema,
    LegInput as LegInputSchema,
    Leg as LegSchema,
    ListVehicleSchedulesRequest as ListVehicleSchedulesRequestSchema,
    ListVehicleSchedulesResponse as ListVehicleSchedulesResponseSchema,
    Paging as PagingSchema,
    UpdateVehicleScheduleRequest as UpdateVehicleScheduleRequestSchema,
    VehicleSchedule as VehicleScheduleSchema,
    ScheduleConflict as ScheduleConflictSchema,
    Vehicle as VehicleSchema,
    Location as LocationSchema,
    Block as BlockSchema,
    BlockEdge as BlockEdgeSchema,
    PatchBlockRequest as PatchBlockRequestSchema,
)


def to_vehicle(vehicle: ApplicationVehicle) -> VehicleSchema:
    return VehicleSchema(id=int(vehicle.id), code=vehicle.code)


def to_location(location: ApplicationLocation) -> LocationSchema:
    return LocationSchema(id=int(location.id), code=location.code)


def to_block_edge(edge: ApplicationBlockEdge) -> BlockEdgeSchema:
    return BlockEdgeSchema(
        id=int(edge.id),
        origin_location_id=int(edge.origin_location_id),
        destination_location_id=int(edge.destination_location_id),
    )


def to_block_edges(edges: list[ApplicationBlockEdge]) -> list[BlockEdgeSchema]:
    return [to_block_edge(edge) for edge in edges]


def to_block(block: ApplicationBlock) -> BlockSchema:
    return BlockSchema(
        id=int(block.id),
        code=block.code,
        traversal_time=int(block.traversal_time.total_seconds()),
        edges=to_block_edges(block.edges),
    )


def to_vehicles(vehicles: list[ApplicationVehicle]) -> list[VehicleSchema]:
    return [to_vehicle(vehicle) for vehicle in vehicles]


def to_locations(locations: list[ApplicationLocation]) -> list[LocationSchema]:
    return [to_location(location) for location in locations]


def to_blocks(blocks: list[ApplicationBlock]) -> list[BlockSchema]:
    return [to_block(block) for block in blocks]


def to_patch_block_command(request: PatchBlockRequestSchema) -> PatchBlockCommand:
    return PatchBlockCommand(traversal_time=timedelta(seconds=request.traversal_time))


def to_create_vehicle_schedule_command(
    request: CreateVehicleScheduleRequestSchema,
) -> CreateVehicleScheduleCommand:
    return CreateVehicleScheduleCommand(
        vehicle_id=request.vehicle_id,
        init_departed_at=datetime.fromtimestamp(
            request.init_departed_at, tz=timezone.utc
        ).replace(tzinfo=None),
        legs=[to_create_vehicle_schedule_leg_command(leg) for leg in request.legs],
    )


def to_create_vehicle_schedule_leg_command(
    leg: LegInputSchema,
) -> LegCommand:
    return LegCommand(
        block_edge_id=leg.block_edge_id,
        exit_dwell_time=timedelta(seconds=leg.exit_dwell_time),
    )


def to_update_vehicle_schedule_command(
    request: UpdateVehicleScheduleRequestSchema,
) -> UpdateVehicleScheduleCommand:
    return UpdateVehicleScheduleCommand(
        vehicle_id=request.vehicle_id,
        init_departed_at=datetime.fromtimestamp(
            request.init_departed_at, tz=timezone.utc
        ).replace(tzinfo=None),
        legs=[to_create_vehicle_schedule_leg_command(leg) for leg in request.legs],
    )


def to_list_vehicle_schedules_query(
    request: ListVehicleSchedulesRequestSchema,
) -> ListVehicleSchedulesQuery:
    return ListVehicleSchedulesQuery(
        is_active=request.is_active,
        limit=request.limit,
        page=request.page,
        sort=request.parsed_sort,
    )


def unix_seconds(value: datetime) -> int:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return int(value.timestamp())


def to_vehicle_schedule(dto: ApplicationVehicleSchedule) -> VehicleScheduleSchema:
    return VehicleScheduleSchema(
        id=dto.id,
        vehicle_id=dto.vehicle_id,
        init_departed_at=unix_seconds(dto.init_departed_at),
        final_arrived_at=unix_seconds(dto.final_arrived_at),
        conflicts=[ScheduleConflictSchema(conflict.name) for conflict in dto.conflicts],
        legs=[
            LegSchema(
                block_id=leg.block_id,
                block_edge_id=leg.block_edge_id,
                arrived_at=unix_seconds(leg.arrived_at),
                departed_at=unix_seconds(leg.departed_at),
                exit_dwell_time=int(leg.exit_dwell_time.total_seconds()),
            )
            for leg in dto.legs
        ],
    )


def to_vehicle_schedules(
    dtos: list[ApplicationVehicleSchedule],
) -> list[VehicleScheduleSchema]:
    return [to_vehicle_schedule(dto) for dto in dtos]


def to_list_vehicle_schedules_response(
    result: tuple[list[ApplicationVehicleSchedule], ApplicationPaging],
) -> ListVehicleSchedulesResponseSchema:
    vehicle_schedules, paging = result
    return ListVehicleSchedulesResponseSchema(
        vehicle_schedules=to_vehicle_schedules(vehicle_schedules),
        paging=PagingSchema(
            current_page=paging.current_page,
            page_size=paging.page_size,
            total_count=paging.total_count,
            total_pages=paging.total_pages,
        ),
    )
