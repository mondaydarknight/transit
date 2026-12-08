from backend.domain.entity.ids import (
    BlockEdgeId,
    BlockId,
    LocationId,
    ScheduleId,
    VehicleId,
)
from backend.domain.entity.vehicle_schedule import (
    VehicleSchedule,
    Leg,
)
from backend.domain.entity.topology import (
    Location,
    LocationType,
)
from backend.infrastructure.persistence.models.schemas.block import Block as PiccoloBlock
from backend.infrastructure.persistence.models.schemas.block_edge import BlockEdge as PiccoloBlockEdge
from backend.infrastructure.persistence.models.schemas.interlocking_group import InterlockingGroup as PiccoloInterlockingGroup
from backend.infrastructure.persistence.models.schemas.location import Location as PiccoloLocation
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import VehicleSchedule as PiccoloSchedule
from backend.infrastructure.persistence.models.schemas.vehicle_schedule_leg import VehicleScheduleLeg


def to_location(row: PiccoloLocation) -> Location:
    return Location(
        id=LocationId(row.id),
        code=row.code,
        type=LocationType(row.type),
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
        legs=[to_schedule_leg(leg) for leg in row._legs],
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def to_schedules(rows: list[PiccoloSchedule]) -> list[VehicleSchedule]:
    return [to_schedule(row) for row in rows]

