from __future__ import annotations

from abc import ABC, abstractmethod

from backend.domain.entity.topology import Block


class BlockRepository(ABC):
    @abstractmethod
    async def list(self, block_edge_ids: list[int]) -> list[Block]: ...

    @abstractmethod
    async def list_all(self) -> list[Block]: ...
