from __future__ import annotations

from abc import ABC, abstractmethod

from backend.domain.entity.topology import Block


class BlockRepository(ABC):
    @abstractmethod
    async def get_by_id(self, block_id: int) -> Block | None: ...

    @abstractmethod
    async def list(self, block_edge_ids: list[int]) -> list[Block]: ...

    @abstractmethod
    async def list_all(self) -> list[Block]: ...

    @abstractmethod
    async def save(self, block: Block) -> None: ...
