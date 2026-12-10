from __future__ import annotations

from datetime import datetime, timezone

from backend.domain.entity.ids import ScheduleId
from backend.domain.entity.vehicle_schedule import VehicleSchedule
from backend.domain.repository.vehicle_schedule_repository import VehicleScheduleRepository
from backend.application.dtos import Sort
from backend.infrastructure.persistence.mappers import (
    to_schedule,
    to_schedules,
)
from backend.infrastructure.persistence.models.vehicle_schedule import VehicleScheduleModel
from backend.infrastructure.persistence.models.vehicle_schedule_leg import VehicleScheduleLegModel
from backend.infrastructure.persistence.mappers import (
    to_vehicle_schedule_leg_rows,
    to_vehicle_schedule_row,
)
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import (
    VehicleSchedule as PiccoloVehicleSchedule,
)
from backend.infrastructure.persistence.models.schemas.vehicle_schedule_leg import (
    VehicleScheduleLeg as PiccoloVehicleScheduleLeg,
)


class PiccoloVehicleScheduleRepository(VehicleScheduleRepository):
    def __init__(
        self,
        vehicle_schedule_dao: VehicleScheduleModel | None = None,
        leg_dao: VehicleScheduleLegModel | None = None,
    ):
        self.vehicle_schedule_dao = vehicle_schedule_dao or VehicleScheduleModel()
        self.leg_dao = leg_dao or VehicleScheduleLegModel()

    async def get_by_id(self, vehicle_schedule_id: int) -> VehicleSchedule | None:
        piccolo_schedule = await self.vehicle_schedule_dao.get_by_id(vehicle_schedule_id)
        if piccolo_schedule is None:
            return None
        piccolo_schedule._legs = await self.leg_dao.list_by_schedule_ids(
            [vehicle_schedule_id]
        )
        return to_schedule(piccolo_schedule)

    async def save(self, schedule: VehicleSchedule) -> None:
        schedule_row = to_vehicle_schedule_row(schedule)
        async with PiccoloVehicleSchedule._meta.db.transaction():
            if schedule.id is None:
                await self.vehicle_schedule_dao.insert(schedule_row)
            else:
                await self.vehicle_schedule_dao.update(
                    int(schedule.id), schedule_row
                )
                await self.leg_dao.delete_by_schedule_id(int(schedule.id))
            if schedule_row.id is None:
                raise RuntimeError("Inserted vehicle schedule did not receive an id")
            leg_rows = to_vehicle_schedule_leg_rows(schedule, schedule_row.id)
            for leg_row in leg_rows:
                await self.leg_dao.insert(leg_row)

        schedule.id = ScheduleId(schedule_row.id)
        schedule.created_at = schedule_row.created_at
        schedule.updated_at = schedule_row.updated_at
        for domain_leg, leg_row in zip(schedule.legs, leg_rows):
            domain_leg.id = leg_row.id
            domain_leg.created_at = leg_row.created_at
            domain_leg.updated_at = leg_row.updated_at

    async def delete(self, vehicle_schedule_id: int) -> None:
        async with PiccoloVehicleSchedule._meta.db.transaction():
            await self.leg_dao.delete_by_schedule_id(vehicle_schedule_id)
            await self.vehicle_schedule_dao.delete_by_id(vehicle_schedule_id)

    async def exists_by_overlapping_schedule(
        self,
        vehicle_id: int,
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> bool:
        return await self.vehicle_schedule_dao.exists_by_overlapping_schedule(
            vehicle_id,
            init_departed_at,
            final_arrived_at,
            exclude_vehicle_schedule_id,
        )

    async def list(
        self,
        block_ids: list[int],
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> list[VehicleSchedule]:
        matching_legs = await self.leg_dao.list_overlapping(
            block_ids,
            init_departed_at,
            final_arrived_at,
            exclude_vehicle_schedule_id,
        )
        schedule_ids = {leg.vehicle_schedule_id for leg in matching_legs}
        piccolo_schedules = await self.vehicle_schedule_dao.list_by_ids(
            list(schedule_ids), init_departed_at, final_arrived_at
        )
        if not piccolo_schedules:
            return []

        schedule_ids = [schedule.id for schedule in piccolo_schedules]
        all_legs = await self.leg_dao.list_by_schedule_ids(schedule_ids)
        legs_by_schedule: dict[int, list[PiccoloVehicleScheduleLeg]] = {}
        for leg in all_legs:
            legs_by_schedule.setdefault(leg.vehicle_schedule_id, []).append(leg)
        for schedule in piccolo_schedules:
            schedule._legs = legs_by_schedule.get(schedule.id, [])
        return to_schedules(piccolo_schedules)

    async def list_with_pagination(
        self, is_active: bool | None, limit: int, page: int, sort: Sort
    ) -> tuple[list[VehicleSchedule], int]:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        total = await self.vehicle_schedule_dao.count_list(is_active, now)
        piccolo_schedules = await self.vehicle_schedule_dao.list(
            is_active, limit, page, sort, now
        )
        schedule_ids = [schedule.id for schedule in piccolo_schedules]
        legs = await self.leg_dao.list_by_schedule_ids(schedule_ids)
        legs_by_schedule: dict[int, list[PiccoloVehicleScheduleLeg]] = {}
        for leg in legs:
            legs_by_schedule.setdefault(leg.vehicle_schedule_id, []).append(leg)
        for schedule in piccolo_schedules:
            schedule._legs = legs_by_schedule.get(schedule.id, [])
        return to_schedules(piccolo_schedules), total
