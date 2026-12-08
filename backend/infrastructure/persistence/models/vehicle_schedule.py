from datetime import datetime

from backend.application.dtos import Sort, SortOrder
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import VehicleSchedule


class VehicleScheduleModel:
    async def get_by_id(self, vehicle_schedule_id: int) -> VehicleSchedule | None:
        return await VehicleSchedule.objects().where(
            VehicleSchedule.id == vehicle_schedule_id
        ).first()

    @staticmethod
    def _apply_conditions(
        query, is_active: bool | None, now: datetime
    ):
        if is_active is True:
            return query.where(VehicleSchedule.final_arrived_at < now)
        if is_active is False:
            return query.where(VehicleSchedule.final_arrived_at >= now)
        return query

    async def count_list(self, is_active: bool | None, now: datetime) -> int:
        query = self._apply_conditions(VehicleSchedule.count(), is_active, now)
        return await query

    async def list(
        self,
        is_active: bool | None,
        limit: int,
        page: int,
        sort: Sort,
        now: datetime,
    ) -> list[VehicleSchedule]:
        sort_column = getattr(VehicleSchedule, sort.field)
        ascending = sort.order is SortOrder.ASC
        query = self._apply_conditions(VehicleSchedule.objects(), is_active, now)
        schedules = await query.order_by(sort_column, ascending=ascending).limit(
            limit
        ).offset((page - 1) * limit)
        return schedules
