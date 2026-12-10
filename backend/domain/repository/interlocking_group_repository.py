from abc import ABC, abstractmethod

from backend.domain.entity.topology import InterlockingGroup


class InterlockingGroupRepository(ABC):
    @abstractmethod
    async def list(self, block_ids: list[int]) -> list[InterlockingGroup]: ...
