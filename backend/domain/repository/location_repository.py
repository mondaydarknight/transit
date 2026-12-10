from abc import ABC, abstractmethod

from backend.domain.entity.topology import Location


class LocationRepository(ABC):
    @abstractmethod
    async def list(self, location_ids: list[int]) -> list[Location]: ...
