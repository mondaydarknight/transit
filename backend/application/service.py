from backend.domain.repository.vehicle_schedule_repository import VehicleScheduleRepository
from backend.application.dtos import (
    ListVehicleSchedulesQuery,
    Paging,
    VehicleSchedule,
)
from backend.application.mappers import assemble_paging, to_vehicle_schedules

class Service:
    def __init__(
        self,
        vehicle_schedule_repository: VehicleScheduleRepository,
    ):
        self.vehicle_schedule_repository = vehicle_schedule_repository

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
