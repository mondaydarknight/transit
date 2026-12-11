from backend.domain.entity.ids import (
    BlockEdgeId,
    BlockId,
    InterlockingGroupId,
    LocationId,
    ScheduleId,
    VehicleId,
)
from backend.domain.entity.vehicle_schedule import (
    VehicleSchedule,
    Leg,
    ScheduleConflict,
)
from backend.domain.entity.ids import VehicleId
from backend.domain.entity.vehicle import Vehicle
from backend.domain.entity.topology import (
    Block,
    BlockEdge,
    InterlockingGroup,
    Location,
    LocationType,
    Yard,
)
from backend.infrastructure.persistence.models.schemas.block import Block as PiccoloBlock
from backend.infrastructure.persistence.models.schemas.block_edge import BlockEdge as PiccoloBlockEdge
from backend.infrastructure.persistence.models.schemas.interlocking_group import InterlockingGroup as PiccoloInterlockingGroup
from backend.infrastructure.persistence.models.schemas.location import Location as PiccoloLocation
from backend.infrastructure.persistence.models.schemas.vehicle import Vehicle as PiccoloVehicle
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import VehicleSchedule as PiccoloSchedule
from backend.infrastructure.persistence.models.schemas.vehicle_schedule_leg import VehicleScheduleLeg


def to_location(row: PiccoloLocation) -> Location:
    location_type = LocationType(row.type)
    if location_type is LocationType.YARD:
        return Yard(
            id=LocationId(row.id),
            code=row.code,
            type=location_type,
        )
    return Location(
        id=LocationId(row.id),
        code=row.code,
        type=location_type,
    )


def to_block_edge(row: PiccoloBlockEdge) -> BlockEdge:
    return BlockEdge(
        id=BlockEdgeId(row.id),
        origin_location_id=LocationId(row.origin_location_id),
        destination_location_id=LocationId(row.destination_location_id),
    )


def to_block(row: PiccoloBlock, edge_rows: list[PiccoloBlockEdge]) -> Block:
    return Block(
        id=BlockId(row.id),
        code=row.code,
        traversal_time=row.traversal_time,
        battery_cost=row.battery_cost,
        edges=[to_block_edge(edge) for edge in edge_rows],
    )


def to_interlocking_group(
    row: PiccoloInterlockingGroup, block_ids: set[int]
) -> InterlockingGroup:
    return InterlockingGroup(
        id=InterlockingGroupId(row.id),
        block_ids=frozenset(BlockId(block_id) for block_id in block_ids),
    )


def to_schedule_leg(row: VehicleScheduleLeg) -> Leg:
    return Leg(
        block_id=BlockId(row.block_id),
        block_edge_id=BlockEdgeId(row.block_edge_id),
        arrived_at=row.arrived_at,
        departed_at=row.departed_at,
        exit_dwell_time=row.exit_dwell_time,
        id=row.id,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def to_schedule(row: PiccoloSchedule) -> VehicleSchedule:
    return VehicleSchedule(
        id=ScheduleId(row.id),
        vehicle_id=VehicleId(row.vehicle_id),
        init_departed_at=row.init_departed_at,
        final_arrived_at=row.final_arrived_at,
        conflicts=[ScheduleConflict(conflict) for conflict in (row.conflicts or [])],
        legs=[to_schedule_leg(leg) for leg in row._legs],
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def to_schedules(rows: list[PiccoloSchedule]) -> list[VehicleSchedule]:
    return [to_schedule(row) for row in rows]


def to_vehicle_schedule_row(schedule: VehicleSchedule) -> PiccoloSchedule:
    return PiccoloSchedule(
        vehicle_id=int(schedule.vehicle_id),
        init_departed_at=schedule.init_departed_at,
        final_arrived_at=schedule.final_arrived_at,
        conflicts=[int(conflict) for conflict in schedule.conflicts],
    )


def to_vehicle(row: PiccoloVehicle) -> Vehicle:
    return Vehicle(
        id=VehicleId(row.id),
        code=row.code,
        battery_level=row.battery_level,
    )


def to_vehicle_schedule_leg_rows(
    schedule: VehicleSchedule, vehicle_schedule_id: int
) -> list[VehicleScheduleLeg]:
    return [
        VehicleScheduleLeg(
            vehicle_schedule_id=vehicle_schedule_id,
            block_id=int(leg.block_id),
            block_edge_id=int(leg.block_edge_id),
            arrived_at=leg.arrived_at,
            departed_at=leg.departed_at,
            exit_dwell_time=leg.exit_dwell_time,
        )
        for leg in schedule.legs
    ]
