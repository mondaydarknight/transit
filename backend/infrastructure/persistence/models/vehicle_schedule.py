from datetime import datetime

from backend.application.dtos import Sort, SortOrder
from backend.infrastructure.persistence.models.schemas.vehicle_schedule import VehicleSchedule


class VehicleScheduleModel:
    async def get_by_id(self, vehicle_schedule_id: int) -> VehicleSchedule | None:
        return await VehicleSchedule.objects().where(
            VehicleSchedule.id == vehicle_schedule_id
        ).first()

    async def insert(self, schedule: VehicleSchedule) -> None:
        inserted = await VehicleSchedule.insert(schedule).returning(
            VehicleSchedule.id,
            VehicleSchedule.created_at,
            VehicleSchedule.updated_at,
        )
        schedule.id = inserted[0]["id"]
        schedule.created_at = inserted[0]["created_at"]
        schedule.updated_at = inserted[0]["updated_at"]

    async def update(
        self, vehicle_schedule_id: int, schedule: VehicleSchedule
    ) -> None:
        updated = await VehicleSchedule.update(
            {
                VehicleSchedule.vehicle_id: schedule.vehicle_id,
                VehicleSchedule.init_departed_at: schedule.init_departed_at,
                VehicleSchedule.final_arrived_at: schedule.final_arrived_at,
                VehicleSchedule.conflicts: schedule.conflicts,
            }
        ).where(
            VehicleSchedule.id == vehicle_schedule_id
        ).returning(
            VehicleSchedule.id,
            VehicleSchedule.created_at,
            VehicleSchedule.updated_at,
        )
        if not updated:
            raise RuntimeError("Vehicle schedule disappeared before update")
        schedule.id = updated[0]["id"]
        schedule.created_at = updated[0]["created_at"]
        schedule.updated_at = updated[0]["updated_at"]

    async def delete_by_id(self, vehicle_schedule_id: int) -> None:
        await VehicleSchedule.delete().where(
            VehicleSchedule.id == vehicle_schedule_id
        )

    async def exists_by_overlapping_schedule(
        self,
        vehicle_id: int,
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> bool:
        overlapping_interval = (
            (VehicleSchedule.init_departed_at < final_arrived_at)
            & (VehicleSchedule.final_arrived_at > init_departed_at)
        )
        query = VehicleSchedule.exists().where(
            VehicleSchedule.vehicle_id == vehicle_id
        ).where(overlapping_interval)
        if exclude_vehicle_schedule_id is not None:
            query = query.where(VehicleSchedule.id != exclude_vehicle_schedule_id)
        return await query

    async def list_by_ids(
        self,
        vehicle_schedule_ids: list[int],
        init_departed_at: datetime,
        final_arrived_at: datetime,
    ) -> list[VehicleSchedule]:
        if not vehicle_schedule_ids:
            return []
        return await VehicleSchedule.objects().where(
            VehicleSchedule.id.is_in(vehicle_schedule_ids)
        ).where(
            VehicleSchedule.init_departed_at < final_arrived_at
        ).where(
            VehicleSchedule.final_arrived_at > init_departed_at
        )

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
