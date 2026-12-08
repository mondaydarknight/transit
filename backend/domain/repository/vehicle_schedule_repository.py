from abc import ABC, abstractmethod

from backend.application.dtos import Sort
from backend.domain.entity.vehicle_schedule import VehicleSchedule


class VehicleScheduleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, vehicle_schedule_id: int) -> VehicleSchedule | None: ...

    @abstractmethod
    async def list_with_pagination(
        self,
        is_active: bool | None,
        limit: int,
        page: int,
        sort: Sort,
    ) -> tuple[list[VehicleSchedule], int]: ...
