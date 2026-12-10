from backend.application.dtos import Leg, Paging, VehicleSchedule
from backend.domain.entity.vehicle_schedule import Leg as DomainLeg
from backend.domain.entity.vehicle_schedule import VehicleSchedule as DomainVehicleSchedule


def to_schedule_leg(leg: DomainLeg) -> Leg:
    return Leg(
        block_id=leg.block_id,
        block_edge_id=leg.block_edge_id,
        arrived_at=leg.arrived_at,
        departed_at=leg.departed_at,
        exit_dwell_time=leg.exit_dwell_time,
    )


def to_schedule(schedule: DomainVehicleSchedule) -> VehicleSchedule:
    return VehicleSchedule(
        id=schedule.id,
        vehicle_id=schedule.vehicle_id,
        init_departed_at=schedule.init_departed_at,
        final_arrived_at=schedule.final_arrived_at,
        conflicts=list(schedule.conflicts),
        legs=[to_schedule_leg(leg) for leg in schedule.legs],
    )


def to_schedules(
    schedules: list[DomainVehicleSchedule],
) -> list[VehicleSchedule]:
    return [to_schedule(schedule) for schedule in schedules]


def assemble_paging(limit: int, page: int, total: int) -> Paging:
    return Paging(
        current_page=page,
        page_size=limit,
        total_count=total,
        total_pages=max(1, (total - 1) // limit + 1),
    )
