import csv
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from backend.domain.entity.topology import LocationType
from backend.domain.repository.vehicle_schedule_repository import VehicleScheduleRepository
from backend.domain.entity.vehicle_schedule import (
    Leg as DomainLeg,
    VehicleSchedule as DomainVehicleSchedule,
    VehicleId,
)
from backend.domain.repository.block_repository import BlockRepository
from backend.domain.repository.location_repository import LocationRepository
from backend.domain.repository.interlocking_group_repository import (
    InterlockingGroupRepository,
)
from backend.domain.repository.vehicle_repository import VehicleRepository
from backend.application.errors import (
    BlockNotFound,
    InvalidBlockEdgeIDs,
    InvalidVehicleID,
    VehicleTimeOverlap,
    VehicleScheduleNotFound,
)
from backend.application.dtos import (
    Block as BlockDTO,
    CreateVehicleScheduleCommand,
    LegCommand,
    ListVehicleSchedulesQuery,
    Location as LocationDTO,
    Paging,
    PatchBlockCommand,
    UpdateVehicleScheduleCommand,
    Vehicle as VehicleDTO,
    VehicleSchedule,
)
from backend.application.mappers import (
    assemble_paging,
    to_block,
    to_blocks,
    to_locations,
    to_schedule,
    to_schedules,
    to_vehicles,
)

logger = logging.getLogger(__name__)
LOCAL_TIMEZONE = ZoneInfo("Asia/Taipei")
DWELL_TIME = timedelta(seconds=60)


class Service:
    def __init__(
        self,
        vehicle_schedule_repository: VehicleScheduleRepository,
        vehicle_repository: VehicleRepository,
        block_repository: BlockRepository,
        interlocking_group_repository: InterlockingGroupRepository,
        location_repository: LocationRepository,
    ):
        self.vehicle_schedule_repository = vehicle_schedule_repository
        self.vehicle_repository = vehicle_repository
        self.block_repository = block_repository
        self.interlocking_group_repository = interlocking_group_repository
        self.location_repository = location_repository

    async def create_vehicle_schedule(
        self, command: CreateVehicleScheduleCommand
    ) -> VehicleSchedule:
        vehicle = await self.vehicle_repository.get_by_id(command.vehicle_id)
        if vehicle is None:
            raise InvalidVehicleID()

        block_edge_ids = [leg.block_edge_id for leg in command.legs]
        blocks = await self.block_repository.list(block_edge_ids)
        edge_lookup = {
            int(edge.id): (block, edge)
            for block in blocks
            for edge in block.edges
        }
        if any(block_edge_id not in edge_lookup for block_edge_id in block_edge_ids):
            raise InvalidBlockEdgeIDs()

        ordered_block_edges = [edge_lookup[edge_id] for edge_id in block_edge_ids]
        location_ids = list({
            int(location_id)
            for _, edge in ordered_block_edges
            for location_id in (edge.origin_location_id, edge.destination_location_id)
        })
        locations = await self.location_repository.list(location_ids)
        domain_legs: list[DomainLeg] = []
        current_time = command.init_departed_at
        for request_leg, (block, edge) in zip(command.legs, ordered_block_edges):
            schedule_leg = DomainLeg.create(
                block=block,
                edge=edge,
                started_at=current_time,
                exit_dwell_time=request_leg.exit_dwell_time,
            )
            domain_legs.append(schedule_leg)
            current_time = schedule_leg.arrived_at

        final_arrived_at = domain_legs[-1].arrived_at
        if await self.vehicle_schedule_repository.exists_by_overlapping_schedule(
            command.vehicle_id,
            command.init_departed_at,
            final_arrived_at,
        ):
            raise VehicleTimeOverlap()

        block_ids = {int(block.id) for block, _ in ordered_block_edges}
        interlocking_groups = await self.interlocking_group_repository.list(block_ids)
        occupied_block_ids = set(block_ids)
        for group in interlocking_groups:
            occupied_block_ids.update(int(block_id) for block_id in group.block_ids)
        occupied_schedules = await self.vehicle_schedule_repository.list(
            list(occupied_block_ids),
            command.init_departed_at,
            final_arrived_at,
        )

        domain_schedule = DomainVehicleSchedule.create(
            vehicle_id=VehicleId(command.vehicle_id),
            init_departed_at=command.init_departed_at,
            legs=domain_legs,
            block_edges=[edge for _, edge in ordered_block_edges],
            occupied_schedules=occupied_schedules,
            interlocking_groups=interlocking_groups,
            blocks=[block for block, _ in ordered_block_edges],
            locations=locations,
            vehicle=vehicle,
        )

        await self.vehicle_schedule_repository.save(domain_schedule)
        return to_schedule(domain_schedule)

    async def auto_generate_schedules(
        self, file_path: str | Path
    ) -> list[VehicleSchedule]:
        with Path(file_path).open(newline="", encoding="utf-8-sig") as csv_file:
            rows = list(csv.DictReader(csv_file))

        vehicle_codes = list(dict.fromkeys(row["vehicle_code"] for row in rows))
        vehicles = await self.vehicle_repository.list_by_codes(vehicle_codes)
        locations = await self.location_repository.list_all()
        blocks = await self.block_repository.list_all()
        vehicle_by_code = {vehicle.code: vehicle for vehicle in vehicles}
        location_by_code = {location.code: location for location in locations}
        block_by_code = {block.code: block for block in blocks}
        today = datetime.now(LOCAL_TIMEZONE).date()
        schedules: list[VehicleSchedule] = []

        for row in rows:
            path = [part.strip() for part in row["path"].split(">")]
            legs: list[LegCommand] = []
            for index in range(0, len(path) - 2, 2):
                origin_code, block_code, destination_code = path[index : index + 3]
                origin = location_by_code[origin_code]
                destination = location_by_code[destination_code]
                block = block_by_code[block_code]
                edge = next(
                    edge
                    for edge in block.edges
                    if edge.origin_location_id == origin.id
                    and edge.destination_location_id == destination.id
                )
                dwell_time = (
                    DWELL_TIME
                    if index > 0 and origin.type is LocationType.PLATFORM
                    else timedelta(0)
                )
                legs.append(
                    LegCommand(
                        block_edge_id=int(edge.id),
                        exit_dwell_time=dwell_time,
                    )
                )

            vehicle = vehicle_by_code[row["vehicle_code"]]
            departure = datetime.strptime(row["departure"], "%H:%M").time()
            init_departed_at = datetime.combine(
                today, departure, tzinfo=LOCAL_TIMEZONE
            ).astimezone(timezone.utc).replace(tzinfo=None)
            try:
                schedule = await self.create_vehicle_schedule(
                    CreateVehicleScheduleCommand(
                        vehicle_id=int(vehicle.id),
                        init_departed_at=init_departed_at,
                        legs=legs,
                    )
                )
            except Exception as exc:
                raise RuntimeError(
                    f"Failed to create schedule for {row['vehicle_code']} "
                    f"departing at {row['departure']}"
                ) from exc
            if schedule.conflicts:
                conflict_codes = ", ".join(
                    conflict.name for conflict in schedule.conflicts
                )
                raise RuntimeError(
                    f"Schedule {schedule.id} has conflicts: {conflict_codes}"
                )
            logger.info(
                "Created schedule %s for %s at %s",
                schedule.id,
                row["vehicle_code"],
                row["departure"],
            )
            schedules.append(schedule)

        return schedules

    async def list_vehicles(self) -> list[VehicleDTO]:
        return to_vehicles(await self.vehicle_repository.list_all())

    async def list_locations(self) -> list[LocationDTO]:
        return to_locations(await self.location_repository.list_all())

    async def list_blocks(self) -> list[BlockDTO]:
        return to_blocks(await self.block_repository.list_all())

    async def patch_block(self, block_id: int, command: PatchBlockCommand) -> BlockDTO:
        block = await self.block_repository.get_by_id(block_id)
        if block is None:
            raise BlockNotFound()

        block.configure_traversal(command.traversal_time)
        await self.block_repository.save(block)
        return to_block(block)

    async def update_vehicle_schedule(
        self,
        vehicle_schedule_id: int,
        command: UpdateVehicleScheduleCommand,
    ) -> VehicleSchedule:
        vehicle_schedule = await self.vehicle_schedule_repository.get_by_id(
            vehicle_schedule_id
        )
        if vehicle_schedule is None:
            raise VehicleScheduleNotFound()

        vehicle = await self.vehicle_repository.get_by_id(command.vehicle_id)
        if vehicle is None:
            raise InvalidVehicleID()

        block_edge_ids = [leg.block_edge_id for leg in command.legs]
        blocks = await self.block_repository.list(block_edge_ids)
        edge_lookup = {
            int(edge.id): (block, edge)
            for block in blocks
            for edge in block.edges
        }
        if any(block_edge_id not in edge_lookup for block_edge_id in block_edge_ids):
            raise InvalidBlockEdgeIDs()

        ordered_block_edges = [edge_lookup[edge_id] for edge_id in block_edge_ids]
        location_ids = list({
            int(location_id)
            for _, edge in ordered_block_edges
            for location_id in (edge.origin_location_id, edge.destination_location_id)
        })
        locations = await self.location_repository.list(location_ids)
        domain_legs: list[DomainLeg] = []
        current_time = command.init_departed_at
        for request_leg, (block, edge) in zip(command.legs, ordered_block_edges):
            schedule_leg = DomainLeg.create(
                block=block,
                edge=edge,
                started_at=current_time,
                exit_dwell_time=request_leg.exit_dwell_time,
            )
            domain_legs.append(schedule_leg)
            current_time = schedule_leg.arrived_at

        final_arrived_at = domain_legs[-1].arrived_at
        if await self.vehicle_schedule_repository.exists_by_overlapping_schedule(
            command.vehicle_id,
            command.init_departed_at,
            final_arrived_at,
            exclude_vehicle_schedule_id=vehicle_schedule_id,
        ):
            raise VehicleTimeOverlap()

        block_ids = {int(block.id) for block, _ in ordered_block_edges}
        interlocking_groups = await self.interlocking_group_repository.list(block_ids)
        occupied_block_ids = set(block_ids)
        for group in interlocking_groups:
            occupied_block_ids.update(int(block_id) for block_id in group.block_ids)
        occupied_schedules = await self.vehicle_schedule_repository.list(
            list(occupied_block_ids),
            command.init_departed_at,
            final_arrived_at,
            exclude_vehicle_schedule_id=vehicle_schedule_id,
        )

        vehicle_schedule.reschedule(
            vehicle_id=VehicleId(command.vehicle_id),
            init_departed_at=command.init_departed_at,
            legs=domain_legs,
            block_edges=[edge for _, edge in ordered_block_edges],
            occupied_schedules=occupied_schedules,
            interlocking_groups=interlocking_groups,
            blocks=[block for block, _ in ordered_block_edges],
            locations=locations,
            vehicle=vehicle,
        )
        await self.vehicle_schedule_repository.save(vehicle_schedule)
        return to_schedule(vehicle_schedule)

    async def get(self, vehicle_schedule_id: int) -> VehicleSchedule:
        schedule = await self.vehicle_schedule_repository.get_by_id(
            vehicle_schedule_id
        )
        if schedule is None:
            raise VehicleScheduleNotFound()
        return to_schedule(schedule)

    async def delete_vehicle_schedule(self, vehicle_schedule_id: int) -> None:
        schedule = await self.vehicle_schedule_repository.get_by_id(
            vehicle_schedule_id
        )
        if schedule is None:
            raise VehicleScheduleNotFound()
        await self.vehicle_schedule_repository.delete(vehicle_schedule_id)

    async def list(
        self, query: ListVehicleSchedulesQuery
    ) -> tuple[list[VehicleSchedule], Paging]:
        schedules, total = await self.vehicle_schedule_repository.list_with_pagination(
            query.is_active, query.limit, query.page, query.sort
        )
        return (
            to_schedules(schedules),
            assemble_paging(query.limit, query.page, total),
        )
