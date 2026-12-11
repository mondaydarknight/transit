from abc import ABC, abstractmethod

from backend.domain.entity.vehicle import Vehicle


class VehicleRepository(ABC):
    @abstractmethod
    async def get_by_id(self, vehicle_id: int) -> Vehicle | None: ...

    @abstractmethod
    async def exists_by_id(self, vehicle_id: int) -> bool: ...

    @abstractmethod
    async def list_by_codes(self, codes: list[str]) -> list[Vehicle]: ...

    @abstractmethod
    async def list_all(self) -> list[Vehicle]: ...
