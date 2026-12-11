from backend.application.dtos import (
    Block,
    BlockEdge,
    Leg,
    Location,
    Paging,
    Vehicle,
    VehicleSchedule,
)
from backend.domain.entity.topology import (
    Block as DomainBlock,
    BlockEdge as DomainBlockEdge,
    Location as DomainLocation,
)
from backend.domain.entity.vehicle import Vehicle as DomainVehicle
from backend.domain.entity.vehicle_schedule import Leg as DomainLeg
from backend.domain.entity.vehicle_schedule import VehicleSchedule as DomainVehicleSchedule


def to_vehicle(vehicle: DomainVehicle) -> Vehicle:
    return Vehicle(id=int(vehicle.id), code=vehicle.code)


def to_location(location: DomainLocation) -> Location:
    return Location(id=int(location.id), code=location.code)


def to_block_edge(edge: DomainBlockEdge) -> BlockEdge:
    return BlockEdge(
        id=int(edge.id),
        origin_location_id=int(edge.origin_location_id),
        destination_location_id=int(edge.destination_location_id),
    )


def to_block_edges(edges: list[DomainBlockEdge]) -> list[BlockEdge]:
    return [to_block_edge(edge) for edge in edges]


def to_block(block: DomainBlock) -> Block:
    return Block(
        id=int(block.id),
        code=block.code,
        traversal_time=block.traversal_time,
        edges=to_block_edges(block.edges),
    )


def to_vehicles(vehicles: list[DomainVehicle]) -> list[Vehicle]:
    return [to_vehicle(vehicle) for vehicle in vehicles]


def to_locations(locations: list[DomainLocation]) -> list[Location]:
    return [to_location(location) for location in locations]


def to_blocks(blocks: list[DomainBlock]) -> list[Block]:
    return [to_block(block) for block in blocks]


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
