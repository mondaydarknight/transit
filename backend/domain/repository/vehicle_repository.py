from abc import ABC, abstractmethod


class VehicleRepository(ABC):
    @abstractmethod
    async def exists_by_id(self, vehicle_id: int) -> bool: ...
