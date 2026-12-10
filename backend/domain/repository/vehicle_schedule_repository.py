from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from backend.application.dtos import Sort
from backend.domain.entity.vehicle_schedule import VehicleSchedule


class VehicleScheduleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, vehicle_schedule_id: int) -> VehicleSchedule | None: ...

    @abstractmethod
    async def save(self, schedule: VehicleSchedule) -> None: ...

    @abstractmethod
    async def delete(self, vehicle_schedule_id: int) -> None: ...

    @abstractmethod
    async def exists_by_overlapping_schedule(
        self,
        vehicle_id: int,
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> bool: ...

    @abstractmethod
    async def list(
        self,
        block_ids: list[int],
        init_departed_at: datetime,
        final_arrived_at: datetime,
        exclude_vehicle_schedule_id: int | None = None,
    ) -> list[VehicleSchedule]: ...

    @abstractmethod
    async def list_with_pagination(
        self,
        is_active: bool | None,
        limit: int,
        page: int,
        sort: Sort,
    ) -> tuple[list[VehicleSchedule], int]: ...
