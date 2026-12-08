from __future__ import annotations

from datetime import datetime, timezone

from backend.domain.entity.vehicle_schedule import VehicleSchedule
from backend.domain.repository.vehicle_schedule_repository import VehicleScheduleRepository
from backend.application.dtos import Sort
from backend.infrastructure.persistence.mappers import (
    to_schedules,
)
from backend.infrastructure.persistence.models.vehicle_schedule import VehicleScheduleModel
from backend.infrastructure.persistence.models.vehicle_schedule_leg import VehicleScheduleLegModel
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
        piccolo_schedule = await self.dao.get_by_id(vehicle_schedule_id)
        if piccolo_schedule is None:
            return None
        return to_vehicle_schedule(piccolo_schedule)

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
